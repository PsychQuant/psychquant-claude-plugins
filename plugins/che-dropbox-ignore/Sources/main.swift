// dropbox-ignore — list folders and files that development tools make in a Dropbox folder, and mark the paths that the
// user chose so that Dropbox no longer syncs them.
//
// A marked path stays on this Mac, and Dropbox deletes it from its server and from the other devices. So only `mark`
// sets an attribute, and only on the paths in its arguments. Build with build.sh, never by hand.
//
// Other people choose names in a shared folder, and each line of the output can end up in a shell. Swift takes `'` and a
// combining character after it for one Character that is not `'`, and the same for `/`. So nothing here compares or
// splits a path by Character: use the functions under "Paths".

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

/// The kind of a full path that has no link in it, or nil when it is not one to list. A path inside one that can be the
/// only copy is part of that copy.
func kind(of path: String) -> Kind? {
    guard let own = kindByName(path) else { return nil }
    if case .madeAgain = own, let outer = folders(above: path).first(where: { isInDropbox($0) && isOnlyCopy($0) }) {
        return .onlyCopy("is inside \(quoted(outer)), which can be the only copy")
    }
    return own
}

func isOnlyCopy(_ path: String) -> Bool {
    if case .onlyCopy = kindByName(path) { return true }
    return false
}

func kindByName(_ path: String) -> Kind? {
    let name = lastPart(path)
    guard let info = status(path) else { return nil }
    if info.st_mode & S_IFMT == S_IFREG {
        // a hard link gives the same file another name, and a mark is on the file
        return info.st_nlink == 1 && madeAgainFiles.contains(where: { ends(name, with: $0) }) ? .madeAgain : nil
    }
    guard info.st_mode & S_IFMT == S_IFDIR else { return nil }
    if madeAgain.contains(name) { return .madeAgain }
    if let reason = onlyCopy[name] { return .onlyCopy(reason) }
    if let found = onlyCopyEndings.first(where: { ends(name, with: $0.ending) }) { return .onlyCopy(found.reason) }
    if name == "build", filesBesideBuild.contains(where: { access(parent(path) + "/" + $0, F_OK) == 0 }) {
        return .onlyCopy("can be a folder of yours with this name")
    }
    return nil
}

// MARK: - Paths

let slash = UInt8(ascii: "/")
func ends(_ text: String, with end: String) -> Bool { text.utf8.suffix(end.utf8.count).elementsEqual(end.utf8) }
func isBelow(_ path: String, _ folder: String) -> Bool { path.utf8.starts(with: folder.utf8) && path.utf8.dropFirst(folder.utf8.count).first == slash }
func isSame(_ one: String, _ other: String) -> Bool { one.utf8.elementsEqual(other.utf8) }
/// Of a full path other than "/".
func lastPart(_ path: String) -> String { String(decoding: path.utf8[path.utf8.index(after: path.utf8.lastIndex(of: slash)!)...], as: UTF8.self) }
func parent(_ path: String) -> String { String(decoding: path.utf8[..<path.utf8.lastIndex(of: slash)!], as: UTF8.self) }

/// The full path without any link in it, or nil when there is no such path.
func real(_ path: String) -> String? {
    guard !path.isEmpty, let found = realpath(path, nil) else { return nil }
    defer { free(found) }
    return String(cString: found)
}

/// Of the path itself, not of what a link names.
func status(_ path: String) -> stat? {
    var info = stat()
    return lstat(path, &info) == 0 ? info : nil
}

/// The path as a shell reads it, on one line.
func quoted(_ path: String) -> String {
    let scalars = path.unicodeScalars
    guard scalars.contains(where: isInvisible) else { return "'" + scalars.map { $0 == "'" ? #"'\''"# : String($0) }.joined() + "'" }
    return "$'" + scalars.map { scalar in
        isInvisible(scalar) || scalar == "'" || scalar == "\\" || scalar == "!"
            ? String(scalar).utf8.map { "\\" + String(UInt16($0) + 0o1000, radix: 8).dropFirst() }.joined() : String(scalar)
    }.joined() + "'"
}

/// Changes the line, or how a person sees it.
func isInvisible(_ scalar: Unicode.Scalar) -> Bool {
    [.control, .format, .lineSeparator, .paragraphSeparator].contains(scalar.properties.generalCategory)
}

let home = getenv("HOME").map { String(cString: $0) } ?? ""
/// Where Dropbox runs on File Provider: this folder, and the place that a link with the name of Dropbox in it leads to.
let fileProviderFolders = [home + "/Library/CloudStorage", home + "/Library/CloudStorage/Dropbox"].compactMap(real)
let dropboxFolders = [home + "/Library/CloudStorage/Dropbox", home + "/Dropbox"].compactMap(real)

func isDropboxFolder(_ path: String) -> Bool { dropboxFolders.contains { isSame(path, $0) } }
func isInDropbox(_ path: String) -> Bool { dropboxFolders.contains { isBelow(path, $0) } }

/// The folders that the path is in, up to the Dropbox folder, the nearest first. One Dropbox folder can be in the other.
func folders(above path: String) -> [String] {
    Array(sequence(first: parent(path)) { parent($0) }.prefix { isInDropbox($0) || isDropboxFolder($0) })
}

// MARK: - The mark

// Both names are from https://help.dropbox.com/sync/ignored-files. Whether they have the effect that the page describes
// was not tested.
let plainMark = "com.dropbox.ignored"
let fileProviderMark = "com.apple.fileprovider.ignore#P"

/// The attribute for the place where the path is. The path has no link in it.
func markName(for path: String) -> String {
    fileProviderFolders.contains { isBelow(path, $0) || isSame(path, $0) } ? fileProviderMark : plainMark
}

func marks(on path: String) -> [String] {
    [plainMark, fileProviderMark].filter { getxattr(path, $0, nil, 0, 0, XATTR_NOFOLLOW) >= 0 }
}

func undoCommand(_ mark: String, _ path: String) -> String {
    "xattr -d \(mark.contains("#") ? "'\(mark)'" : mark) \(path)"
}

let effect = """
    When a path is marked, Dropbox deletes its copy on dropbox.com and on your other devices. The copy on this Mac stays.
    The same happens to what you move into a marked folder later. Files that are only online, and folders with such files,
    cannot be ignored. This is what the help page of Dropbox says; it was not tested.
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

    /// Puts the path in its group. False when it is not one to list.
    mutating func add(_ path: String, onlyMarked: Bool = false) -> Bool {
        let kind = kind(of: path), found = kind == nil && !onlyMarked ? [] : marks(on: path)
        if !found.isEmpty {
            marked.append(quoted(path) + "\n      " + found.joined(separator: ", "))
            if found == [plainMark], markName(for: path) == fileProviderMark { oldMarkOnFileProvider = true }
            return true
        }
        guard let kind, !onlyMarked else { return false }
        if case .onlyCopy(let reason) = kind { only.append(quoted(path) + "\n      " + reason) } else { again.append(quoted(path)) }
        return true
    }

    mutating func look(in folder: String) {
        guard let names = entries(of: folder) else { unread.append(quoted(folder)); return }
        var isComplete = true
        for name in names {
            let path = folder + "/" + name
            guard let info = status(path) else {
                if errno != ENOENT { isComplete = false }       // ENOENT: it was deleted meanwhile
                continue
            }
            if !add(path), info.st_mode & S_IFMT == S_IFDIR { look(in: path) }
        }
        if !isComplete { unread.append(quoted(folder)) }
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
    guard let folder = real(argument), let info = status(folder), info.st_mode & S_IFMT == S_IFDIR else {
        complain("\(quoted(argument)) is not a folder")
        return 1
    }
    guard isInDropbox(folder) || isDropboxFolder(folder) else {
        complain("\(quoted(argument)) is not in ~/Library/CloudStorage/Dropbox or ~/Dropbox")
        return 1
    }
    var listing = Listing()
    // The folder and those around it: a mark on one of them is a mark on all below it.
    for outer in folders(above: folder) { _ = listing.add(outer, onlyMarked: true) }
    if !listing.add(folder, onlyMarked: true), isInDropbox(folder) { _ = listing.add(folder) }
    listing.look(in: folder)
    say("Nothing was changed. This is a list of folders and files that development tools make, in \(quoted(folder)).\n\n\(effect)")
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
    if listing.again.isEmpty && listing.only.isEmpty && listing.marked.isEmpty {
        say("\nNothing of this kind was found\(listing.unread.isEmpty ? "" : " in what could be read").")
    }
    say("""

        To undo a mark, remove the attribute that the path has. The help page says that Dropbox then syncs it again:
          \(undoCommand(plainMark, "<path>"))
          \(undoCommand(fileProviderMark, "<path>"))
        """)
    return listing.unread.isEmpty ? 0 : 1
}

// MARK: - mark

/// Why the path must not be marked, or nil.
func objection(to argument: String, onlyCopyAgreed: Bool) -> String? {
    guard let path = real(argument) else { return "does not exist" }
    // A path that goes through a link can lead to another place than the one that the user saw.
    guard isSame(path, argument) else { return "is not a full path without links. Write it as the preview does" }
    guard isInDropbox(path) else { return "is not in ~/Library/CloudStorage/Dropbox or ~/Dropbox" }
    guard let kind = kind(of: path) else { return "is not one of the paths that the preview lists" }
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
    for path in arguments {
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
    usage: dropbox-ignore [preview [<folder>]]            list what development tools make in a Dropbox folder; changes nothing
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
