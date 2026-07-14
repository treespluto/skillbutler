import Foundation

// MARK: - Skill

struct SkillItem: Codable, Identifiable, Hashable, Equatable {
    let id: String
    let name: String
    let description: String?
    let source_type: String
    let source_ref: String?
    let version: String?
    let enabled: Bool
    let created_at: Int?
    let updated_at: Int?
    let content_hash: String?
    let central_path: String?
    let sync_status: [SyncStatusItem]?

    struct SyncStatusItem: Codable, Hashable, Equatable {
        let agent_key: String
        let status: String
        let synced_at: Int?
    }

    var syncedAgents: [String] {
        sync_status?.filter { $0.status == "synced" }.map(\.agent_key) ?? []
    }

    var agentStatusMap: [String: String] {
        guard let statuses = sync_status else { return [:] }
        return Dictionary(uniqueKeysWithValues: statuses.map { ($0.agent_key, $0.status) })
    }
}

// MARK: - Agent

struct AgentItem: Codable, Identifiable, Equatable {
    var id: String { key }
    let key: String
    let display_name: String
    let is_detected: Bool
    let enabled: Bool
    let sync_mode: String
    let global_skills_dir: String?
}

// MARK: - Doctor

struct DoctorReport: Codable {
    struct Check: Codable {
        let name: String
        let status: String
        let message: String?
    }
    let checks: [Check]
    let summary: String

    var okCount: Int { checks.filter { $0.status == "ok" }.count }
    var totalCount: Int { checks.count }
}

// MARK: - Sidebar

enum SidebarItem: String, CaseIterable, Identifiable {
    case all = "全部"
    case scenarios = "场景"
    case tags = "标签"
    case settings = "设置"

    var id: String { rawValue }
    var icon: String {
        switch self {
        case .all: return "square.grid.2x2"
        case .scenarios: return "folder"
        case .tags: return "tag"
        case .settings: return "gearshape"
        }
    }
}

enum SortOption: String, CaseIterable {
    case name = "名称"
    case recently = "最近安装"
    case synced = "同步状态"

    var icon: String {
        switch self {
        case .name: return "textformat.abc"
        case .recently: return "clock"
        case .synced: return "arrow.triangle.merge"
        }
    }
}
