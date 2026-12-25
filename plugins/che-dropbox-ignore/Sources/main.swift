// dropbox-ignore — list build output in a Dropbox folder, and mark the paths that the user chose so that Dropbox no
// longer syncs them.
//
// A marked path stays on this Mac, and Dropbox deletes it from its server and from the other devices. So only `mark`
// sets an attribute, and only on the paths in its arguments. Build with build.sh, never by hand.

import Darwin

// MARK: - What is listed

/// Folders that a tool usually makes again.
let madeAgain: Set<String> = [
    "node_modules", ".build", ".next", ".nuxt", ".cache", "__pycache__", ".venv", ".tox", ".gradle", ".dart_tool",
    ".pub-cache",
]
/// Files that a tool usually makes again, by the end of the name.
let madeAgainFiles = [".profraw", ".profdata"]
/// Folders that can hold the only copy of something, and what.
let onlyCopy: [String: String] = [
    ".git": "can have commits that were not pushed",
    ".swiftpm": "can have settings of yours",
    "dist": "can be a folder of yours with this name",
    "target": "can be a folder of yours with this name",
    "Pods": "can be a folder of yours with this name",
    "venv": "can be a folder of yours with this name",
    "xcuserdata": "has your settings of Xcode, such as breakpoints",
]
let onlyCopyEndings: [(ending: String, reason: String)] = [
    (".xcodeproj", "is the project itself"),
    (".xcworkspace", "is the workspace itself"),
    (".dSYM", "belongs to one build; a new build makes a different one"),
]
/// "build" is listed only when one of these files is beside it.
let filesBesideBuild = ["package.json", "CMakeLists.txt"]

enum Kind { case madeAgain, onlyCopy(String) }

/// The kind of a path that is no link, or nil when it is not one to list.
func kind(of path: String, isFolder: Bool) -> Kind? {
    let name = lastPart(path)
    guard isFolder else { return madeAgainFiles.contains(where: name.hasSuffix) ? .madeAgain : nil }
    if madeAgain.contains(name) { return .madeAgain }
    if let reason = onlyCopy[name] { return .onlyCopy(reason) }
    if let found = onlyCopyEndings.first(where: { name.hasSuffix($0.ending) }) { return .onlyCopy(found.reason) }
    if name == "build", filesBesideBuild.contains(where: { access(parent(path) + "/" + $0, F_OK) == 0 }) {
        return .onlyCopy("can be a folder of yours with this name")
    }
    return nil
}

// MARK: - Paths

func lastPart(_ path: String) -> String { String(path[path.index(after: path.lastIndex(of: "/")!)...]) }
func parent(_ path: String) -> String { String(path[..<path.lastIndex(of: "/")!]) }

/// The full path without any link in it, or nil when there is no such path.
func real(_ path: String) -> String? {
    guard !path.isEmpty, let found = realpath(path, nil) else { return nil }
    defer { free(found) }
    return String(cString: found)
}

/// The kind of file at the path itself, not at what a link names: S_IFDIR, S_IFLNK, …
func fileType(_ path: String) -> mode_t? {
    var info = stat()
    return lstat(path, &info) == 0 ? info.st_mode & S_IFMT : nil
}

/// The path as a shell reads it, on one line.
func quoted(_ path: String) -> String {
    let changesTheLine = path.unicodeScalars.contains {
        [.control, .format, .lineSeparator, .paragraphSeparator].contains($0.properties.generalCategory)
    }
    guard changesTheLine else { return "'" + path.split(separator: "'", omittingEmptySubsequences: false).joined(separator: #"'\''"#) + "'" }
    let text = path.unicodeScalars.map { scalar -> String in
        switch scalar.properties.generalCategory {
        case .control, .format, .lineSeparator, .paragraphSeparator:
            return String(scalar).utf8.map { "\\" + String(UInt16($0) + 0o1000, radix: 8).dropFirst() }.joined()
        default: return scalar == "'" || scalar == "\\" ? "\\\(scalar)" : String(scalar)
        }
    }
    return "$'" + text.joined() + "'"
}

let home = getenv("HOME").map { String(cString: $0) } ?? ""
let cloudStorage = real(home + "/Library/CloudStorage")
let dropboxFolders = [home + "/Library/CloudStorage/Dropbox", home + "/Dropbox"].compactMap(real)

func isBelow(_ path: String, _ folder: String) -> Bool { path.hasPrefix(folder + "/") }
func isInDropbox(_ path: String) -> Bool { dropboxFolders.contains { path == $0 || isBelow(path, $0) } }

// MARK: - The mark

// Both names are from https://help.dropbox.com/sync/ignored-files. Whether they have the effect that the page describes
// was not tested.
let plainMark = "com.dropbox.ignored"
let fileProviderMark = "com.apple.fileprovider.ignore#P"

/// The attribute for the place where the path is. The path has no link in it.
func markName(for path: String) -> String {
    cloudStorage.map { isBelow(path, $0) } == true ? fileProviderMark : plainMark
}

func marks(on path: String) -> [String] {
    [plainMark, fileProviderMark].filter { getxattr(path, $0, nil, 0, 0, XATTR_NOFOLLOW) >= 0 }
}

func undoCommand(_ mark: String, _ path: String) -> String {
    "xattr -d \(mark.contains("#") ? "'\(mark)'" : mark) \(path)"
}

let effect = """
    When a path is marked, Dropbox deletes its copy on dropbox.com and on your other devices. The copy on this Mac stays.
    This is what the help page of Dropbox says; it was not tested.
    """

// MARK: - Output

func say(_ text: String) { print(text) }
func complain(_ text: String) { fputs("dropbox-ignore: \(text)\n", stderr) }
func group(_ title: String, _ lines: [String]) {
    if !lines.isEmpty { say("\n\(title) (\(lines.count)):\n" + lines.map { "  \($0)" }.joined(separator: "\n")) }
}

// MARK: - preview

struct Listing {
    var again: [String] = [], only: [String] = [], marked: [String] = [], unread: [String] = []
    var oldMarkOnFileProvider = false

    mutating func look(in folder: String) {
        guard let names = entries(of: folder) else { unread.append(quoted(folder)); return }
        for name in names {
            let path = folder + "/" + name
            guard let type = fileType(path), type == S_IFDIR || type == S_IFREG else { continue }
            guard let kind = kind(of: path, isFolder: type == S_IFDIR) else {
                if type == S_IFDIR { look(in: path) }
                continue
            }
            let found = marks(on: path)
            if !found.isEmpty {
                marked.append(quoted(path) + "  # " + found.joined(separator: ", "))
                if found == [plainMark], markName(for: path) == fileProviderMark { oldMarkOnFileProvider = true }
            } else if case .onlyCopy(let reason) = kind {
                only.append(quoted(path) + "  # " + reason)
            } else {
                again.append(quoted(path))
            }
        }
    }

    /// The names in a folder, in order, or nil when it cannot be read to the end.
    func entries(of folder: String) -> [String]? {
        guard let open = opendir(folder) else { return nil }
        defer { closedir(open) }
        var names: [String] = []
        while true {
            errno = 0
            guard let entry = readdir(open) else { break }
            let name = withUnsafePointer(to: entry.pointee.d_name) {
                $0.withMemoryRebound(to: CChar.self, capacity: Int(entry.pointee.d_namlen) + 1) { String(cString: $0) }
            }
            if name != "." && name != ".." { names.append(name) }
        }
        return errno == 0 ? names.sorted() : nil
    }
}

func preview(_ argument: String) -> Int32 {
    guard let folder = real(argument), fileType(folder) == S_IFDIR else {
        complain("\(quoted(argument)) is not a folder")
        return 1
    }
    guard isInDropbox(folder) else {
        complain("\(quoted(argument)) is not in ~/Library/CloudStorage/Dropbox or ~/Dropbox")
        return 1
    }
    var listing = Listing()
    listing.look(in: folder)
    say("Nothing was changed. This is a list of build output in \(quoted(folder)).\n\n\(effect)")
    group("Usually made again by a tool", listing.again)
    group("Might be the only copy; not selected, name each one that you want", listing.only)
    group("Already marked", listing.marked)
    if listing.oldMarkOnFileProvider {
        say("""
              \(plainMark) alone is not the mark that the help page names for this folder. It is not known whether it has an
              effect here.
            """)
    }
    group("Could not read", listing.unread)
    if listing.again.isEmpty && listing.only.isEmpty && listing.marked.isEmpty { say("\nNo build output was found.") }
    say("""

        To undo a mark, remove the attribute that the path has. Then Dropbox syncs the copy on this Mac again:
          \(undoCommand(plainMark, "<path>"))
          \(undoCommand(fileProviderMark, "<path>"))
        """)
    return listing.unread.isEmpty ? 0 : 1
}

// MARK: - mark

/// Why the path must not be marked, or nil.
func objection(to argument: String, onlyCopyAgreed: Bool) -> String? {
    guard let type = argument.isEmpty ? nil : fileType(argument) else { return "does not exist" }
    guard type == S_IFDIR || type == S_IFREG else { return "is a link or a special file" }
    guard let path = real(argument) else { return "does not exist" }
    guard isInDropbox(path) else { return "is not in ~/Library/CloudStorage/Dropbox or ~/Dropbox" }
    guard !dropboxFolders.contains(path), let kind = kind(of: path, isFolder: type == S_IFDIR) else {
        return "is not one of the names that the preview lists"
    }
    if case .onlyCopy(let reason) = kind, !onlyCopyAgreed {
        return "\(reason), so it needs --only-copy-ok, after the user agreed to this path"
    }
    return nil
}

func mark(_ arguments: [String], onlyCopyAgreed: Bool) -> Int32 {
    let objections = arguments.compactMap { argument in
        objection(to: argument, onlyCopyAgreed: onlyCopyAgreed).map { "\(quoted(argument)) \($0)" }
    }
    guard objections.isEmpty else {
        objections.forEach(complain)
        complain("nothing was marked")
        return 1
    }
    var done: [String] = [], before: [String] = [], undo: [String] = [], failed = false
    for path in arguments.compactMap(real) {
        // XATTR_CREATE: a value that is there stays as it is
        if setxattr(path, markName(for: path), "1", 1, 0, XATTR_NOFOLLOW | XATTR_CREATE) == 0 {
            done.append(quoted(path))
            undo += marks(on: path).map { undoCommand($0, quoted(path)) }
        } else if errno == EEXIST {
            before.append(quoted(path))
        } else {
            complain("\(quoted(path)) was not marked: \(String(cString: strerror(errno)))")
            failed = true
        }
    }
    if !done.isEmpty { say(effect) }
    group("Marked", done)
    group("Marked before, not changed", before)
    group("To undo", undo)
    return failed ? 1 : 0
}

// MARK: - Start

let usage = """
    usage: dropbox-ignore [preview [<folder>]]            list build output in a Dropbox folder; changes nothing
           dropbox-ignore mark [--only-copy-ok] <path>…   mark these paths, after the user agreed to each of them
           dropbox-ignore version
    """

func run(_ arguments: [String]) -> Int32 {
    let rest = Array(arguments.dropFirst())
    switch arguments.first {
    case nil: return preview(".")
    case "preview" where rest.count <= 1: return preview(rest.first ?? ".")
    case "mark" where rest.first == "--only-copy-ok" && rest.count > 1: return mark(Array(rest.dropFirst()), onlyCopyAgreed: true)
    case "mark" where !rest.isEmpty && rest != ["--only-copy-ok"]: return mark(rest, onlyCopyAgreed: false)
    case "version" where rest.isEmpty: say("built from main.swift with SHA-256 \(sourceSHA256)"); return 0
    default: fputs(usage + "\n", stderr); return 64
    }
}

exit(run(Array(CommandLine.arguments.dropFirst())))
