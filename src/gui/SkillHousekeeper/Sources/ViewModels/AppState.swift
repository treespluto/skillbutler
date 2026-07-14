import SwiftUI
import Combine

@MainActor
final class AppState: ObservableObject {
    @Published var skills: [SkillItem] = []
    @Published var agents: [AgentItem] = []
    @Published var selectedSkill: SkillItem?
    @Published var selectedSidebar: SidebarItem = .all
    @Published var searchText = ""
    @Published var sortOption: SortOption = .name
    @Published var isLoading = false
    @Published var errorMessage: String?
    @Published var doctorReport: DoctorReport?
    @Published var toastMessage: String?
    @Published var showToast = false

    private let bridge = CLIBridge.shared
    private var cancellables = Set<AnyCancellable>()

    // MARK: - Filtered & Sorted

    var filteredSkills: [SkillItem] {
        var result = skills
        if !searchText.isEmpty {
            result = result.filter {
                $0.name.localizedCaseInsensitiveContains(searchText)
                || ($0.description?.localizedCaseInsensitiveContains(searchText) ?? false)
            }
        }
        switch sortOption {
        case .name:
            result.sort { $0.name.localizedCompare($1.name) == .orderedAscending }
        case .recently:
            result.sort { ($0.created_at ?? 0) > ($1.created_at ?? 0) }
        case .synced:
            result.sort { $0.syncedAgents.count > $1.syncedAgents.count }
        }
        return result
    }

    // MARK: - Actions

    func refresh() {
        Task {
            isLoading = true
            defer { isLoading = false }
            do {
                skills = try bridge.listSkills()
                agents = try bridge.listAgents()
                if let current = selectedSkill {
                    selectedSkill = skills.first { $0.id == current.id }
                }
            } catch {
                errorMessage = error.localizedDescription
            }
        }
    }

    func installSkill(path: String) {
        Task {
            isLoading = true
            defer { isLoading = false }
            do {
                let skill = try bridge.installSkill(path)
                skills.append(skill)
                toast("✅ 已安装: \(skill.name)")
                refresh()
            } catch {
                toast("❌ 安装失败: \(error.localizedDescription)")
            }
        }
    }

    func uninstallSkill(_ skill: SkillItem) {
        Task {
            isLoading = true
            defer { isLoading = false }
            do {
                try bridge.uninstallSkill(skill.name)
                skills.removeAll { $0.id == skill.id }
                if selectedSkill?.id == skill.id { selectedSkill = nil }
                toast("🗑️ 已卸载: \(skill.name)")
            } catch {
                toast("❌ 卸载失败: \(error.localizedDescription)")
            }
        }
    }

    func syncSkill(_ skill: SkillItem, agent: String? = nil) {
        Task {
            do {
                try bridge.syncSkill(skill.name, agent: agent)
                toast("✅ 同步完成: \(skill.name)")
                refresh()
            } catch {
                toast("❌ 同步失败: \(error.localizedDescription)")
            }
        }
    }

    func unsyncSkill(_ skill: SkillItem, agent: String? = nil) {
        Task {
            do {
                try bridge.unsyncSkill(skill.name, agent: agent)
                toast("🔗 已取消同步: \(skill.name)")
                refresh()
            } catch {
                toast("❌ \(error.localizedDescription)")
            }
        }
    }

    func runDoctor() {
        Task {
            isLoading = true
            defer { isLoading = false }
            do {
                doctorReport = try bridge.runDoctor()
            } catch {
                toast("❌ 健康检查失败: \(error.localizedDescription)")
            }
        }
    }

    // MARK: - Toast

    private func toast(_ message: String) {
        toastMessage = message
        showToast = true
        Task {
            try? await Task.sleep(nanoseconds: 2_500_000_000)
            withAnimation(.easeOut(duration: 0.3)) { showToast = false }
        }
    }
}
