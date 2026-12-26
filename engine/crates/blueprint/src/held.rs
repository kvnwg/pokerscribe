//! One copy of a big file in memory for everybody in a program who asks for the same one.

use std::sync::{Arc, Mutex, Weak};

/// What is open, by what it was asked for as. It holds nothing open itself: the last to drop a file closes it.
pub struct Held<K, T>(Mutex<Vec<(K, Weak<T>)>>);

impl<K: PartialEq, T> Held<K, T> {
    pub const fn new() -> Held<K, T> {
        Held(Mutex::new(Vec::new()))
    }

    /// The one that somebody holds under `key`, or else what `open` gives. Two who ask at once don't both open it: one waits for the other.
    pub fn get<E>(&self, key: K, open: impl FnOnce() -> Result<T, E>) -> Result<Arc<T>, E> {
        let mut held = self.0.lock().unwrap_or_else(|e| e.into_inner());
        held.retain(|x| x.1.strong_count() > 0);
        if let Some(it) = held.iter().find(|x| x.0 == key).and_then(|x| x.1.upgrade()) {
            return Ok(it);
        }
        let it = Arc::new(open()?);
        held.push((key, Arc::downgrade(&it)));
        Ok(it)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn one_copy_for_all_who_ask_for_the_same_as_long_as_somebody_holds_it() {
        let held: Held<&str, u32> = Held::new();
        let ok = |x| move || Ok::<u32, String>(x);
        let first = held.get("a", ok(1)).unwrap();
        assert!(Arc::ptr_eq(&first, &held.get("a", ok(2)).unwrap()));
        assert_eq!((*held.get("b", ok(3)).unwrap(), *first), (3, 1), "another name, another file");
        assert_eq!(held.get("c", || Err("gone".to_string())), Err("gone".into()));
        assert_eq!(*held.get("c", ok(4)).unwrap(), 4, "a file that couldn't be opened is tried again");
        drop(first);
        assert_eq!(*held.get("a", ok(5)).unwrap(), 5, "nobody held it any more");
    }
}
