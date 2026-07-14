import Foundation

/// 通过 Process 调用 `skh --json` CLI 获取数据
final class CLIBridge {
    static let shared = CLIBridge()

    private let executable: String

    private init() {
        if let pipxPath = CLIBridge.findExecutable("skh") {
            executable = pipxPath
        } else {
            executable = "/usr/bin/python3"
        }
    }

    func run(_ args: [String]) throws -> Data {
        let process = Process()
        let stdoutPipe = Pipe()
        let stderrPipe = Pipe()

        if executable.hasSuffix("python3") {
            process.executableURL = URL(fileURLWithPath: executable)
            process.arguments = ["-m", "src.main"] + args
            process.currentDirectoryURL = URL(fileURLWithPath: projectRoot())
        } else {
            process.executableURL = URL(fileURLWithPath: executable)
            process.arguments = args
        }

        process.standardOutput = stdoutPipe
        process.standardError = stderrPipe
        process.environment = ProcessInfo.processInfo.environment

        try process.run()
        process.waitUntilExit()

        guard process.terminationStatus == 0 else {
            let errData = stderrPipe.fileHandleForReading.readDataToEndOfFile()
            let errStr = String(data: errData, encoding: .utf8) ?? "unknown error"
            throw CLIError.commandFailed(errStr)
        }

        return stdoutPipe.fileHandleForReading.readDataToEndOfFile()
    }

    func runJSON(_ args: [String]) throws -> Data {
        try run(["--json"] + args)
    }

    func listSkills() throws -> [SkillItem] {
        try JSONDecoder().decode([SkillItem].self, from: try runJSON(["list"]))
    }

    func listAgents() throws -> [AgentItem] {
        try JSONDecoder().decode([AgentItem].self, from: try runJSON(["agent", "list"]))
    }

    func getSkillInfo(_ name: String) throws -> SkillItem {
        try JSONDecoder().decode(SkillItem.self, from: try runJSON(["info", name]))
    }

    func installSkill(_ path: String) throws -> SkillItem {
        try JSONDecoder().decode(SkillItem.self, from: try runJSON(["install", path, "--no-sync"]))
    }

    func uninstallSkill(_ name: String) throws {
        _ = try runJSON(["uninstall", name, "--force"])
    }

    func syncSkill(_ name: String, agent: String? = nil) throws {
        var args = ["sync", "--skill", name]
        if let agent { args += ["--agent", agent] }
        _ = try runJSON(args)
    }

    func unsyncSkill(_ name: String, agent: String? = nil) throws {
        var args = ["unsync", name]
        if let agent { args += ["--agent", agent] }
        _ = try runJSON(args)
    }

    func runDoctor() throws -> DoctorReport {
        try JSONDecoder().decode(DoctorReport.self, from: try runJSON(["doctor"]))
    }

    private func projectRoot() -> String {
        // Walk up from bundle to find project root containing src/
        var url = URL(fileURLWithPath: #file)
        while url.path != "/" {
            let srcDir = url.appendingPathComponent("src")
            var isDir: ObjCBool = false
            if FileManager.default.fileExists(atPath: srcDir.path, isDirectory: &isDir), isDir.boolValue {
                return url.path
            }
            url.deleteLastPathComponent()
        }
        return NSHomeDirectory() + "/MyProjects/skill-housekeeper"
    }

    private static func findExecutable(_ name: String) -> String? {
        let process = Process()
        process.executableURL = URL(fileURLWithPath: "/usr/bin/which")
        process.arguments = [name]
        let pipe = Pipe()
        process.standardOutput = pipe
        process.standardError = FileHandle.nullDevice
        do {
            try process.run()
            process.waitUntilExit()
            if process.terminationStatus == 0 {
                let data = pipe.fileHandleForReading.readDataToEndOfFile()
                let path = String(data: data, encoding: .utf8)?
                    .trimmingCharacters(in: .whitespacesAndNewlines)
                if let path, !path.isEmpty { return path }
            }
        } catch {}
        return nil
    }
}

enum CLIError: LocalizedError {
    case commandFailed(String)
    var errorDescription: String? {
        switch self {
        case .commandFailed(let msg): return "CLI 命令失败: \(msg)"
        }
    }
}
