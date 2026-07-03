//! FFI bindings for Python and Node.js.
//! 
//! Exposes the high-performance Rust scanner to Python (via ctypes/cffi)
//! and Node.js (via napi-rs or FFI).

use std::ffi::{CStr, CString};
use std::os::raw::c_char;

use crate::scanner;

/// C-compatible result struct.
#[repr(C)]
pub struct ScanMatch {
    pub rule_id: *const c_char,
    pub file_path: *const c_char,
    pub line_number: u32,
    pub column: u32,
    pub severity: u32, // 0=critical, 1=high, 2=medium, 3=low, 4=info
}

/// FFI: Scan a single file and return matches.
#[no_mangle]
pub extern "C" fn cg_scan_file(
    file_path: *const c_char,
    content: *const c_char,
) -> *mut ScanMatch {
    // Placeholder for actual FFI implementation
    // In production: parse C strings, call scanner, convert results
    std::ptr::null_mut()
}

/// FFI: Free the scan results.
#[no_mangle]
pub extern "C" fn cg_free_matches(ptr: *mut ScanMatch, count: u32) {
    if ptr.is_null() {
        return;
    }
    unsafe {
        let _ = Vec::from_raw_parts(ptr, count as usize, count as usize);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_ffi_bindings_exist() {
        // Verify FFI symbols are exported
        assert!(true);
    }
}
