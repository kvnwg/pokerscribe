//! The link arguments of a Python extension module, for a build without maturin.
//!
//! The cloud jobs (`tools/s1b_bp2/job.py` and the jobs before it) build the bindings with
//! `cargo build -p py --features python` and copy the library to `pokerscribe_engine.abi3.so`.
//! On macOS an extension module leaves Python's own symbols for the interpreter to supply when it
//! loads the module, which the linker allows only with `-undefined dynamic_lookup`; maturin
//! passes that itself, a plain cargo build gets it from here (PyO3's own advice for building
//! without maturin). Elsewhere it adds nothing.

fn main() {
    #[cfg(feature = "python")]
    pyo3_build_config::add_extension_module_link_args();
}
