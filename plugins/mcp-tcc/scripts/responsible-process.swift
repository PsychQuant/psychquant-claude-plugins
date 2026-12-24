#!/usr/bin/env swift
// Says which process macOS checks for the permissions (TCC) of each given process: its "responsible process".
// That is often not its parent. It only reads, and needs no root.
//
//     responsible-process.swift <pid>...
//
// The function that answers is not documented, so it is looked up at run time: without it, this says so and exits 69.

import Darwin

func path(of pid: pid_t) -> String {
    var buffer = [CChar](repeating: 0, count: 4096)
    guard proc_pidpath(pid, &buffer, UInt32(buffer.count)) > 0 else { return "(path unknown)" }
    // One line for each process: a line break or a terminal escape in a path is printed as text.
    return String(cString: buffer).unicodeScalars.map { scalar in
        switch scalar.properties.generalCategory {
        case .control, .format, .lineSeparator, .paragraphSeparator: return scalar.escaped(asASCII: true)
        default: return String(scalar)
        }
    }.joined()
}

func fail(_ message: String, _ status: Int32) -> Never {
    fputs(message + "\n", stderr)
    exit(status)
}

let pids = CommandLine.arguments.dropFirst().compactMap { pid_t($0) }.filter { $0 > 0 }
guard !pids.isEmpty, pids.count == CommandLine.arguments.count - 1 else {
    fail("usage: responsible-process.swift <pid>...", 64)
}

let everywhere = UnsafeMutableRawPointer(bitPattern: -2)    // RTLD_DEFAULT
guard let symbol = dlsym(everywhere, "responsibility_get_pid_responsible_for_pid") else {
    fail("cannot measure: this macOS has no responsibility_get_pid_responsible_for_pid", 69)
}
let responsible = unsafeBitCast(symbol, to: (@convention(c) (pid_t) -> pid_t).self)

var status: Int32 = 0
for pid in pids {
    let answer = responsible(pid)
    if answer <= 0 {
        print("\(pid): no answer (no such process, or not one that you may ask about)")
        status = 1
    } else if answer == pid {
        print("\(pid) \(path(of: pid)): responsible for itself")
    } else {
        print("\(pid) \(path(of: pid)): responsible process \(answer) \(path(of: answer))")
    }
}
exit(status)
