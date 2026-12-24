//! The smallest HTTP client the adapter needs: JSON over one kept-open connection to a server
//! on this machine. Any other address is refused, so a match can never leave the machine.

use std::io::{BufRead, BufReader, Read, Write};
use std::net::{SocketAddr, TcpStream};
use std::time::Duration;

/// The longest answer read, far above any real one.
const MAX_BODY: usize = 1 << 20;

pub struct Client {
    addr: SocketAddr,
    timeout: Duration,
    conn: Option<BufReader<TcpStream>>,
}

/// `127.0.0.1:PORT` or `[::1]:PORT`.
pub fn local_address(text: &str) -> Result<SocketAddr, String> {
    let addr: SocketAddr = text
        .parse()
        .map_err(|_| format!("{text:?} is not an address like 127.0.0.1:8080"))?;
    if !addr.ip().is_loopback() {
        return Err(format!("{addr} is not on this machine: only 127.0.0.1"));
    }
    Ok(addr)
}

impl Client {
    pub fn new(addr: SocketAddr, timeout: Duration) -> Result<Client, String> {
        let addr = local_address(&addr.to_string())?;
        Ok(Client {
            addr,
            timeout,
            conn: None,
        })
    }

    /// Status and body. A kept connection the server has closed is opened again once; asking
    /// twice is safe, since the server keeps nothing between requests.
    pub fn request(
        &mut self,
        method: &str,
        path: &str,
        body: &str,
    ) -> Result<(u16, String), String> {
        let reused = self.conn.is_some();
        match self.try_request(method, path, body) {
            Err(_) if reused => {
                self.conn = None;
                self.try_request(method, path, body)
            }
            r => r,
        }
        .map_err(|e| {
            self.conn = None;
            format!("{method} {path} at {}: {e}", self.addr)
        })
    }

    fn try_request(
        &mut self,
        method: &str,
        path: &str,
        body: &str,
    ) -> std::io::Result<(u16, String)> {
        self.send(method, path, body)?;
        self.receive()
    }

    fn send(&mut self, method: &str, path: &str, body: &str) -> std::io::Result<()> {
        if self.conn.is_none() {
            let s = TcpStream::connect_timeout(&self.addr, self.timeout)?;
            s.set_nodelay(true)?;
            s.set_read_timeout(Some(self.timeout))?;
            s.set_write_timeout(Some(self.timeout))?;
            self.conn = Some(BufReader::new(s));
        }
        let conn = self.conn.as_mut().expect("just opened");
        let head = format!(
            "{method} {path} HTTP/1.1\r\nhost: localhost\r\ncontent-type: application/json\r\ncontent-length: {}\r\n\r\n",
            body.len()
        );
        conn.get_mut().write_all((head + body).as_bytes())
    }

    /// The next answer on the open connection.
    fn receive(&mut self) -> std::io::Result<(u16, String)> {
        let bad = |m: &str| std::io::Error::new(std::io::ErrorKind::InvalidData, m.to_string());
        let conn = self
            .conn
            .as_mut()
            .ok_or_else(|| bad("the server closed the connection"))?;
        let mut line = String::new();
        if conn.read_line(&mut line)? == 0 {
            return Err(bad("the server closed the connection"));
        }
        let status = line
            .split_whitespace()
            .nth(1)
            .and_then(|s| s.parse::<u16>().ok())
            .ok_or_else(|| bad("no HTTP status"))?;
        let (mut length, mut close) = (None, false);
        loop {
            line.clear();
            if conn.read_line(&mut line)? == 0 {
                return Err(bad("the answer stops in its headers"));
            }
            let l = line.trim_end();
            if l.is_empty() {
                break;
            }
            let (name, value) = l.split_once(':').ok_or_else(|| bad("a bad header"))?;
            match name.to_ascii_lowercase().as_str() {
                "content-length" => length = value.trim().parse::<usize>().ok(),
                "connection" => close = value.trim().eq_ignore_ascii_case("close"),
                _ => {}
            }
        }
        let length = length.ok_or_else(|| bad("no content-length"))?;
        if length > MAX_BODY {
            return Err(bad("the answer is too long"));
        }
        let mut buf = vec![0; length];
        conn.read_exact(&mut buf)?;
        if close {
            self.conn = None;
        }
        let text = String::from_utf8(buf).map_err(|_| bad("the answer is not UTF-8"))?;
        Ok((status, text))
    }
}

/// The answers to many questions, in order: one question at a time on each connection, all of the
/// connections at once. That saves most of the waiting. (Several questions waiting on one connection would
/// be slower: small packets in a row wait 40 ms for each other's receipt.)
pub fn request_all(
    clients: &mut [Client],
    method: &str,
    path: &str,
    bodies: &[String],
) -> Result<Vec<(u16, String)>, String> {
    let mut answers = Vec::with_capacity(bodies.len());
    for some in bodies.chunks(clients.len().max(1)) {
        let sent: Vec<bool> = some
            .iter()
            .zip(clients.iter_mut())
            .map(|(b, c)| c.send(method, path, b).is_ok())
            .collect();
        for ((body, client), sent) in some.iter().zip(clients.iter_mut()).zip(sent) {
            answers.push(match client.receive() {
                Ok(answer) if sent => answer,
                // A kept connection the server has closed. Asking twice is safe, as in `request`.
                _ => {
                    client.conn = None;
                    client.request(method, path, body)?
                }
            });
        }
    }
    Ok(answers)
}
