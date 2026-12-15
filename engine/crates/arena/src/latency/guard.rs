//! The deadline guard.

use std::panic::{catch_unwind, AssertUnwindSafe};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::mpsc::{channel, Receiver, RecvTimeoutError, Sender};
use std::sync::Arc;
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

/// What the agent's thread is asked to do, in the order asked.
enum Work {
    /// A decision ([`Player::act`]).
    Decide,
    /// [`Player::begin_hand`].
    Begin,
    /// [`Player::end_hand`], with this seat's result as the caller's view had it.
    End(Option<i64>),
}

struct Job {
    id: u64,
    work: Work,
    state: State,
    seat: usize,
    seed: u64,
    rake: Rake,
}

type Probs = Option<Vec<(Action, f64)>>;

struct Reply {
    id: u64,
    /// A decision's action and chances; `None` for the start or end of a hand. `Err`: the
    /// agent panicked.
    answer: Result<Option<(Action, Probs)>, ()>,
}

/// A player behind a deadline (see the module notes in `latency`).
///
/// The agent lives on a thread of its own and is reached only through one queue, so it sees
/// every call in the order it was made: decisions, and the start and end of each hand (each
/// with an owned copy of the hand). A start or end of a hand is never dropped: if the agent
/// is still working on a late decision, it waits in the queue and reaches the agent, in
/// order, once the agent is free (an agent that learns from its hands, L3's X, misses none
/// of them, the slow ones included). Only a failed agent is told nothing more.
pub struct Guarded {
    fallback: Box<dyn Player>,
    guard: Duration,
    drain: Duration,
    jobs: Option<Sender<Job>>,
    replies: Receiver<Reply>,
    stop: Arc<AtomicBool>,
    next_id: u64,
    /// The id of the last call the agent hasn't finished yet (a late decision, or a start or
    /// end of a hand queued behind one): while it is set, decisions fall back as busy.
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
        let (jobs, inbox) = channel::<Job>();
        let (outbox, replies) = channel::<Reply>();
        let stop = Arc::new(AtomicBool::new(false));
        let worker_stop = Arc::clone(&stop);
        let mut agent = agent;
        thread::Builder::new()
            .name("latency-guarded-agent".into())
            .spawn(move || {
                for job in inbox {
                    let answer = catch_unwind(AssertUnwindSafe(|| {
                        let view = View::new(&job.state, job.seat, job.seed).with_rake(job.rake);
                        match job.work {
                            Work::Decide => {
                                worker_stop.store(false, Ordering::SeqCst);
                                let a = agent.act(&view);
                                Some((a, agent.probabilities().map(|p| p.to_vec())))
                            }
                            Work::Begin => {
                                agent.begin_hand(&view);
                                None
                            }
                            Work::End(net) => {
                                let view = match net {
                                    Some(net) => {
                                        View::finished(&job.state, job.seat, job.seed, net)
                                            .with_rake(job.rake)
                                    }
                                    None => view,
                                };
                                agent.end_hand(&view);
                                None
                            }
                        }
                    }))
                    .map_err(|_| ());
                    let failed = answer.is_err();
                    if outbox.send(Reply { id: job.id, answer }).is_err() || failed {
                        break;
                    }
                }
            })
            .expect("the agent's thread starts");
        Guarded {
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

    /// How long `begin_hand` and `end_hand` wait for the agent to finish them (behind a late
    /// decision, if one is still running) before returning (10 minutes by default); outside
    /// the decision clock. A call not finished by then stays queued and reaches the agent, in
    /// order, once it is free; until then decisions fall back as busy.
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

    /// Takes the replies that have come, without waiting (`None`) or waiting up to `wait`
    /// for the pending call to finish.
    fn collect_late(&mut self, wait: Option<Duration>) {
        let Some(id) = self.pending else { return };
        let deadline = wait.map(|d| Instant::now() + d);
        loop {
            let r = match deadline {
                None => self.replies.try_recv().map_err(|_| ()),
                Some(t) => self
                    .replies
                    .recv_timeout(t.saturating_duration_since(Instant::now()))
                    .map_err(|_| ()),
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

    /// Queues `work` on `view`'s hand for the agent and sends it.
    fn send(&mut self, work: Work, view: &View<'_>) -> Option<u64> {
        let id = self.next_id;
        self.next_id += 1;
        let job = Job {
            id,
            work,
            state: view.state().clone(),
            seat: view.seat(),
            seed: view.seed(),
            rake: view.rake(),
        };
        let sent = self.jobs.as_ref().is_some_and(|j| j.send(job).is_ok());
        if !sent {
            self.failed = true;
            return None;
        }
        Some(id)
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
        let Some(id) = self.send(Work::Decide, view) else {
            return (self.fallback_act(view), Source::Failed);
        };
        let deadline = Instant::now() + self.guard;
        loop {
            let left = deadline.saturating_duration_since(Instant::now());
            match self.replies.recv_timeout(left) {
                Ok(reply) if reply.id != id => continue,
                Ok(Reply {
                    answer: Ok(Some((a, probs))),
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
                    answer: Err(()) | Ok(None),
                    ..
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

    /// Queues the start or end of a hand for the agent, behind anything it is still doing,
    /// and waits up to the drain time for it to be done (see [`Guarded::with_drain`]). A
    /// failed agent is told nothing more.
    fn hand(&mut self, work: Work, view: &View<'_>) {
        self.collect_late(None);
        if self.failed {
            return;
        }
        if let Some(id) = self.send(work, view) {
            self.pending = Some(id);
            self.collect_late(Some(self.drain));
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
        self.hand(Work::Begin, view);
    }

    fn end_hand(&mut self, view: &View<'_>) {
        self.fallback.end_hand(view);
        self.hand(Work::End(view.net()), view);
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

#[cfg(test)]
mod tests {
    use super::*;
    use nlhe::Config;
    use std::sync::Mutex;

    struct Nets(Arc<Mutex<Vec<Option<i64>>>>);

    impl Player for Nets {
        fn act(&mut self, view: &View<'_>) -> Action {
            view.check_or_call()
        }
        fn end_hand(&mut self, view: &View<'_>) {
            self.0.lock().unwrap().push(view.net());
        }
    }

    /// The end of a hand reaches the agent with the seat's result, as the caller's view had
    /// it, and with the hand's rake.
    #[test]
    fn the_end_of_a_hand_carries_its_result() {
        let nets = Arc::new(Mutex::new(Vec::new()));
        let mut g = Guarded::new(
            Box::new(Nets(Arc::clone(&nets))),
            Box::new(|v: &View<'_>| v.check_or_call()),
            Duration::from_secs(5),
        );
        let config = Config::new(&[10_000, 10_000], 50, 100, 0, 0).unwrap();
        let s = State::from_seed(&config, 3);
        g.end_hand(&View::finished(&s, 0, 1, -250));
        g.end_hand(&View::new(&s, 1, 1));
        assert_eq!(*nets.lock().unwrap(), [Some(-250), None]);
    }
}
