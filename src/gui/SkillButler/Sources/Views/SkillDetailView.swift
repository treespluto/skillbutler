import SwiftUI

struct SkillDetailView: View {
    let skill: SkillItem
    @EnvironmentObject var appState: AppState

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 20) {
                // 头部
                headerSection

                Divider()

                // 元信息
                metaSection

                Divider()

                // 同步状态
                syncSection

                Divider()

                // 操作按钮
                actionSection

                Spacer()
            }
            .padding(24)
        }
        .background(VisualEffectView().ignoresSafeArea())
    }

    // MARK: - Header

    private var headerSection: some View {
        HStack(spacing: 14) {
            ZStack {
                RoundedRectangle(cornerRadius: 12)
                    .fill(Color.blue.opacity(0.15))
                    .frame(width: 52, height: 52)
                Image(systemName: "doc.text.fill")
                    .font(.system(size: 22))
                    .foregroundStyle(.blue)
            }

            VStack(alignment: .leading, spacing: 3) {
                Text(skill.name)
                    .font(.system(size: 20, weight: .semibold))
                if let desc = skill.description {
                    Text(desc)
                        .font(.system(size: 13))
                        .foregroundStyle(.secondary)
                }
            }
        }
    }

    // MARK: - Meta

    private var metaSection: some View {
        VStack(alignment: .leading, spacing: 8) {
            SectionHeader("信息")

            MetaRow(icon: "shippingbox", label: "来源", value: skill.source_type)
            if let ref = skill.source_ref {
                MetaRow(icon: "link", label: "路径", value: ref)
            }
            if let ver = skill.version {
                MetaRow(icon: "tag", label: "版本", value: ver)
            }
            if let hash = skill.content_hash {
                MetaRow(icon: "number", label: "哈希", value: String(hash.prefix(12)) + "...")
            }
            if let created = skill.created_at {
                MetaRow(icon: "calendar", label: "安装时间", value: formattedDate(created))
            }
        }
    }

    // MARK: - Sync

    private var syncSection: some View {
        VStack(alignment: .leading, spacing: 8) {
            SectionHeader("同步状态")

            if let statuses = skill.sync_status, !statuses.isEmpty {
                ForEach(statuses, id: \.agent_key) { s in
                    HStack {
                        Circle()
                            .fill(s.status == "synced" ? Color.green : (s.status == "error" ? Color.red : Color.gray.opacity(0.3)))
                            .frame(width: 8, height: 8)
                        Text(agentDisplayName(s.agent_key))
                            .font(.system(size: 13))
                        Spacer()
                        Text(statusLabel(s.status))
                            .font(.system(size: 11))
                            .foregroundStyle(.secondary)
                        if let syncedAt = s.synced_at {
                            Text("· \(formattedDate(syncedAt))")
                                .font(.system(size: 11))
                                .foregroundStyle(.tertiary)
                        }
                    }

                    // 每行的操作按钮
                    HStack(spacing: 8) {
                        if s.status != "synced" {
                            Button("同步") {
                                appState.syncSkill(skill, agent: s.agent_key)
                            }
                            .buttonStyle(.borderedProminent)
                            .controlSize(.small)
                        } else {
                            Button("取消同步") {
                                appState.unsyncSkill(skill, agent: s.agent_key)
                            }
                            .buttonStyle(.bordered)
                            .controlSize(.small)
                        }
                    }
                    .padding(.leading, 16)

                    if s.agent_key != (skill.sync_status?.last?.agent_key ?? "") {
                        Divider().padding(.leading, 16)
                    }
                }
            } else {
                Text("未同步到任何 agent")
                    .font(.system(size: 13))
                    .foregroundStyle(.secondary)
            }
        }
    }

    // MARK: - Actions

    private var actionSection: some View {
        HStack(spacing: 12) {
            Button(action: { appState.syncSkill(skill) }) {
                Label("同步全部", systemImage: "arrow.triangle.merge")
            }
            .buttonStyle(.borderedProminent)
            .controlSize(.regular)

            Button(action: { appState.unsyncSkill(skill) }) {
                Label("全部取消", systemImage: "link.badge.minus")
            }
            .buttonStyle(.bordered)
            .controlSize(.regular)

            Spacer()

            Button(role: .destructive, action: { appState.uninstallSkill(skill) }) {
                Label("卸载", systemImage: "trash")
            }
            .buttonStyle(.bordered)
            .controlSize(.regular)
            .tint(.red)
        }
    }

    // MARK: - Helpers

    private func formattedDate(_ ts: Int) -> String {
        let date = Date(timeIntervalSince1970: TimeInterval(ts))
        let formatter = DateFormatter()
        formatter.dateFormat = "yyyy-MM-dd HH:mm"
        return formatter.string(from: date)
    }

    private func agentDisplayName(_ key: String) -> String {
        appState.agents.first(where: { $0.key == key })?.display_name ?? key
    }

    private func statusLabel(_ status: String) -> String {
        switch status {
        case "synced": return "已同步"
        case "error": return "异常"
        case "pending": return "待同步"
        default: return status
        }
    }
}

// MARK: - Small Reusable Components

struct SectionHeader: View {
    let text: String

    init(_ text: String) {
        self.text = text
    }

    var body: some View {
        Text(text)
            .font(.system(size: 11, weight: .semibold))
            .foregroundStyle(.secondary)
            .textCase(.uppercase)
    }
}

struct MetaRow: View {
    let icon: String
    let label: String
    let value: String

    var body: some View {
        HStack(spacing: 8) {
            Image(systemName: icon)
                .frame(width: 16)
                .foregroundStyle(.secondary)
                .font(.system(size: 11))
            Text(label)
                .font(.system(size: 12))
                .foregroundStyle(.secondary)
            Spacer()
            Text(value)
                .font(.system(size: 12, design: .monospaced))
                .foregroundStyle(.primary)
                .lineLimit(1)
                .truncationMode(.middle)
        }
    }
}
