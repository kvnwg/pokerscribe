//! The deadline guard.

use std::panic::{catch_unwind, AssertUnwindSafe};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::mpsc::{channel, Receiver, RecvTimeoutError, Sender};
use std::sync::{Arc, Mutex};
use std::thread;
use std::time::{Duration, Instant};

use nlhe::{Action, Rake, State};
use serde::{Deserialize, Serialize};

use crate::{Player, View};

/// Where a guarded decision's action came from.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, PartialOrd, Ord, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Source {
    /// The agent answered in time with a legal action.
    Agent,
    /// The agent had not answered by the guard time: the fallback played.
    Timeout,
    /// The agent was still working on an earlier, late decision: the fallback played.
    Busy,
    /// The agent answered in time with an illegal action: the fallback played.
    Invalid,
    /// The agent panicked, now or earlier: the fallback plays from then on.
    Failed,
}

impl Source {
    pub fn is_fallback(self) -> bool {
        self != Source::Agent
    }
}

/// One guarded decision.
#[derive(Clone, Copy, Debug)]
pub struct Outcome {
    pub action: Action,
    pub source: Source,
    /// Wall-clock milliseconds from the call to the action returned, fallback included.
    pub ms: f64,
}

struct Job {
    id: u64,
    state: State,
    seat: usize,
    seed: u64,
    rake: Rake,
}

type Probs = Option<Vec<(Action, f64)>>;

struct Reply {
    id: u64,
    answer: Result<(Action, Probs), ()>,
}

/// A player behind a deadline (see the module notes in `latency`).
pub struct Guarded {
    inner: Arc<Mutex<Box<dyn Player>>>,
    fallback: Box<dyn Player>,
    guard: Duration,
    drain: Duration,
    jobs: Option<Sender<Job>>,
    replies: Receiver<Reply>,
    stop: Arc<AtomicBool>,
    next_id: u64,
    /// The id of a late decision the agent is still working on.
    pending: Option<u64>,
    failed: bool,
    probs: Vec<(Action, f64)>,
    has_probs: bool,
    last: Option<Outcome>,
}

impl Guarded {
    /// `agent` behind a guard of `guard`: after that long without an answer, `fallback`
    /// decides. The guard is the deadline less a margin that covers the fallback and the
    /// hand-over. `fallback` must be fast and must not fail.
    pub fn new(agent: Box<dyn Player>, fallback: Box<dyn Player>, guard: Duration) -> Guarded {
        let inner = Arc::new(Mutex::new(agent));
        let (jobs, inbox) = channel::<Job>();
        let (outbox, replies) = channel::<Reply>();
        let worker = Arc::clone(&inner);
        let stop = Arc::new(AtomicBool::new(false));
        let worker_stop = Arc::clone(&stop);
        thread::Builder::new()
            .name("latency-guarded-agent".into())
            .spawn(move || {
                for job in inbox {
                    worker_stop.store(false, Ordering::SeqCst);
                    let answer = catch_unwind(AssertUnwindSafe(|| {
                        let mut agent = worker.lock().unwrap_or_else(|p| p.into_inner());
                        let view = View::new(&job.state, job.seat, job.seed).with_rake(job.rake);
                        let a = agent.act(&view);
                        (a, agent.probabilities().map(|p| p.to_vec()))
                    }))
                    .map_err(|_| ());
                    if outbox.send(Reply { id: job.id, answer }).is_err() {
                        break;
                    }
                }
            })
            .expect("the agent's thread starts");
        Guarded {
            inner,
            fallback,
            guard,
            drain: Duration::from_secs(600),
            jobs: Some(jobs),
            replies,
            stop,
            next_id: 0,
            pending: None,
            failed: false,
            probs: Vec::new(),
            has_probs: false,
            last: None,
        }
    }

    /// How long `begin_hand` and `end_hand` wait for a late decision to finish before
    /// leaving the agent out of that call (10 minutes by default). Outside the decision
    /// clock.
    pub fn with_drain(mut self, drain: Duration) -> Guarded {
        self.drain = drain;
        self
    }

    /// Set when a decision passes the guard and cleared when the next one starts: an agent
    /// that can stop early (an anytime solve) may watch it to give its threads back.
    pub fn stop_flag(&self) -> Arc<AtomicBool> {
        Arc::clone(&self.stop)
    }

    /// The last decision's outcome.
    pub fn last(&self) -> Option<Outcome> {
        self.last
    }

    /// Takes a late reply if one has come, without waiting.
    fn collect_late(&mut self, wait: Option<Duration>) {
        let Some(id) = self.pending else { return };
        loop {
            let r = match wait {
                None => self.replies.try_recv().map_err(|_| ()),
                Some(d) => self.replies.recv_timeout(d).map_err(|_| ()),
            };
            match r {
                Ok(reply) => {
                    if reply.answer.is_err() {
                        self.failed = true;
                    }
                    if reply.id == id {
                        self.pending = None;
                        return;
                    }
                }
                Err(()) => return,
            }
        }
    }

    fn fallback_act(&mut self, view: &View<'_>) -> Action {
        let mut a = self.fallback.act(view);
        if !view.legal().allows(a) {
            a = view.check_or_fold();
        }
        self.probs.clear();
        self.has_probs = false;
        if let Some(p) = self.fallback.probabilities() {
            self.probs.extend_from_slice(p);
            self.has_probs = true;
        }
        a
    }

    fn decide(&mut self, view: &View<'_>) -> (Action, Source) {
        self.collect_late(None);
        if self.failed {
            return (self.fallback_act(view), Source::Failed);
        }
        if self.pending.is_some() {
            return (self.fallback_act(view), Source::Busy);
        }
        let id = self.next_id;
        self.next_id += 1;
        let job = Job {
            id,
            state: view.state().clone(),
            seat: view.seat(),
            seed: view.seed(),
            rake: view.rake(),
        };
        let sent = self.jobs.as_ref().is_some_and(|j| j.send(job).is_ok());
        if !sent {
            self.failed = true;
            return (self.fallback_act(view), Source::Failed);
        }
        let deadline = Instant::now() + self.guard;
        loop {
            let left = deadline.saturating_duration_since(Instant::now());
            match self.replies.recv_timeout(left) {
                Ok(reply) if reply.id != id => continue,
                Ok(Reply {
                    answer: Ok((a, probs)),
                    ..
                }) => {
                    if !view.legal().allows(a) {
                        return (self.fallback_act(view), Source::Invalid);
                    }
                    self.probs.clear();
                    self.has_probs = probs.is_some();
                    if let Some(p) = probs {
                        self.probs = p;
                    }
                    return (a, Source::Agent);
                }
                Ok(Reply {
                    answer: Err(()), ..
                }) => {
                    self.failed = true;
                    return (self.fallback_act(view), Source::Failed);
                }
                Err(RecvTimeoutError::Timeout) => {
                    self.stop.store(true, Ordering::SeqCst);
                    self.pending = Some(id);
                    return (self.fallback_act(view), Source::Timeout);
                }
                Err(RecvTimeoutError::Disconnected) => {
                    self.failed = true;
                    return (self.fallback_act(view), Source::Failed);
                }
            }
        }
    }

    /// Runs `f` on the agent once any late decision is done (or the drain time passed, in
    /// which case the agent is left out of this call).
    fn with_agent(&mut self, f: impl FnOnce(&mut dyn Player)) {
        self.collect_late(Some(self.drain));
        if self.pending.is_some() || self.failed {
            return;
        }
        let mut agent = self.inner.lock().unwrap_or_else(|p| p.into_inner());
        if catch_unwind(AssertUnwindSafe(|| f(agent.as_mut()))).is_err() {
            self.failed = true;
        }
    }
}

impl Player for Guarded {
    fn act(&mut self, view: &View<'_>) -> Action {
        let t0 = Instant::now();
        let (action, source) = self.decide(view);
        self.last = Some(Outcome {
            action,
            source,
            ms: t0.elapsed().as_secs_f64() * 1000.0,
        });
        action
    }

    fn begin_hand(&mut self, view: &View<'_>) {
        self.fallback.begin_hand(view);
        self.with_agent(|a| a.begin_hand(view));
    }

    fn end_hand(&mut self, view: &View<'_>) {
        self.fallback.end_hand(view);
        self.with_agent(|a| a.end_hand(view));
    }

    /// The chances of whichever player decided, the agent or the fallback.
    fn probabilities(&self) -> Option<&[(Action, f64)]> {
        self.has_probs.then_some(self.probs.as_slice())
    }
}

impl Drop for Guarded {
    /// Closes the agent's queue. A late decision still running is left to finish on its
    /// own thread (never joined: a stuck agent must not hang the caller).
    fn drop(&mut self) {
        self.stop.store(true, Ordering::SeqCst);
        self.jobs = None;
    }
}
