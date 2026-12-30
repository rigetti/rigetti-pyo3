use std::time::Duration;

use pyo3::prelude::*;
use pyo3_async_runtimes::tokio::get_runtime;
use rigetti_pyo3::py_function_sync_async;

py_function_sync_async! {
    /// Does nothing.
    #[pyfunction]
    async fn noop() -> PyResult<u8> {
        Ok(1)
    }
}

// For comparison: the same tokio runtime, without rigetti-pyo3.
#[pyfunction]
fn block_on_noop(py: Python<'_>) {
    py.detach(|| get_runtime().block_on(async {}));
}

#[pyfunction]
fn block_on_sleep(py: Python<'_>) {
    py.detach(|| {
        get_runtime().block_on(async { tokio::time::sleep(Duration::from_millis(10)).await })
    });
}

#[pymodule]
fn forkrepro(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(py_noop, m)?)?;
    m.add_function(wrap_pyfunction!(block_on_noop, m)?)?;
    m.add_function(wrap_pyfunction!(block_on_sleep, m)?)?;
    Ok(())
}
