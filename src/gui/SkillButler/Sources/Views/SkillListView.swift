import SwiftUI

struct SkillListView: View {
    @EnvironmentObject var appState: AppState
    @State private var hoveredSkill: String?

    var body: some View {
        VStack(spacing: 0) {
            // 搜索栏 + 排序
            HStack(spacing: 8) {
                HStack {
                    Image(systemName: "magnifyingglass")
                        .foregroundStyle(.secondary)
                    TextField("搜索 skill...", text: $appState.searchText)
                        .textFieldStyle(.plain)
                        .font(.system(size: 13))
                    if !appState.searchText.isEmpty {
                        Button(action: { appState.searchText = "" }) {
                            Image(systemName: "xmark.circle.fill")
                                .foregroundStyle(.secondary)
                        }
                        .buttonStyle(.plain)
                    }
                }
                .padding(6)
                .background(.quaternary.opacity(0.5))
                .clipShape(RoundedRectangle(cornerRadius: 8))

                Menu {
                    ForEach(SortOption.allCases, id: \.self) { opt in
                        Button(action: { appState.sortOption = opt }) {
                            HStack {
                                Text(opt.rawValue)
                                if appState.sortOption == opt {
                                    Image(systemName: "checkmark")
                                }
                            }
                        }
                    }
                } label: {
                    Image(systemName: appState.sortOption.icon)
                        .font(.system(size: 13))
                }
                .menuStyle(.borderlessButton)
                .frame(width: 28)
            }
            .padding(.horizontal, 12)
            .padding(.vertical, 10)

            Divider()

            // Skill 列表
            if appState.isLoading {
                Spacer()
                ProgressView()
                    .scaleEffect(0.8)
                Spacer()
            } else if appState.filteredSkills.isEmpty {
                Spacer()
                VStack(spacing: 12) {
                    Image(systemName: "shippingbox")
                        .font(.system(size: 36))
                        .foregroundStyle(.secondary)
                    Text("还没有安装任何 skill")
                        .font(.system(size: 13))
                        .foregroundStyle(.secondary)
                    Text("拖拽 SKILL.md 目录到此处安装")
                        .font(.system(size: 11))
                        .foregroundStyle(.tertiary)
                }
                Spacer()
            } else {
                List(selection: $appState.selectedSkill) {
                    ForEach(appState.filteredSkills) { skill in
                        SkillRowView(skill: skill, isHovered: hoveredSkill == skill.id)
                            .tag(skill)
                            .onHover { hovering in
                                withAnimation(.easeOut(duration: 0.15)) {
                                    hoveredSkill = hovering ? skill.id : nil
                                }
                            }
                    }
                }
                .listStyle(.plain)
            }

            // 底部安装按钮
            Divider()
            HStack {
                Button(action: { installFromFinder() }) {
                    Label("安装 Skill", systemImage: "plus.circle.fill")
                        .font(.system(size: 12, weight: .medium))
                }
                .buttonStyle(.plain)
                .foregroundStyle(.blue)

                Spacer()

                Text("\(appState.filteredSkills.count) 个 skill")
                    .font(.system(size: 11))
                    .foregroundStyle(.tertiary)
            }
            .padding(.horizontal, 12)
            .padding(.vertical, 8)
        }
        .onDrop(of: [.fileURL], isTargeted: nil) { providers in
            handleDrop(providers: providers)
            return true
        }
    }

    private func handleDrop(providers: [NSItemProvider]) {
        for provider in providers {
            provider.loadItem(forTypeIdentifier: "public.file-url", options: nil) { item, _ in
                if let data = item as? Data,
                   let url = URL(dataRepresentation: data, relativeTo: nil) {
                    DispatchQueue.main.async {
                        appState.installSkill(path: url.path)
                    }
                }
            }
        }
    }

    private func installFromFinder() {
        let panel = NSOpenPanel()
        panel.canChooseDirectories = true
        panel.canChooseFiles = false
        panel.allowsMultipleSelection = false
        panel.prompt = "安装"
        if panel.runModal() == .OK, let url = panel.url {
            appState.installSkill(path: url.path)
        }
    }
}

// MARK: - Skill Row

struct SkillRowView: View {
    let skill: SkillItem
    let isHovered: Bool

    var body: some View {
        HStack(spacing: 10) {
            // 图标
            ZStack {
                RoundedRectangle(cornerRadius: 7)
                    .fill(skill.enabled ? Color.blue.opacity(0.12) : Color.secondary.opacity(0.08))
                    .frame(width: 34, height: 34)
                Image(systemName: "doc.text.fill")
                    .font(.system(size: 13))
                    .foregroundStyle(skill.enabled ? .blue : .secondary)
            }

            // 文字
            VStack(alignment: .leading, spacing: 2) {
                Text(skill.name)
                    .font(.system(size: 13, weight: .medium))
                    .lineLimit(1)
                if let desc = skill.description, !desc.isEmpty {
                    Text(desc)
                        .font(.system(size: 11))
                        .foregroundStyle(.secondary)
                        .lineLimit(1)
                }
            }

            Spacer()

            // 同步状态小圆点
            if isHovered {
                HStack(spacing: 6) {
                    Button(action: {}) {
                        Image(systemName: "arrow.triangle.merge")
                            .font(.system(size: 11))
                    }
                    .buttonStyle(.plain)
                    .help("同步")

                    Button(action: {}) {
                        Image(systemName: "trash")
                            .font(.system(size: 11))
                    }
                    .buttonStyle(.plain)
                    .help("卸载")
                }
                .transition(.scale.combined(with: .opacity))
            } else {
                HStack(spacing: 3) {
                    ForEach(skill.syncedAgents.prefix(5), id: \.self) { agent in
                        Circle()
                            .fill(syncColor(for: agent))
                            .frame(width: 7, height: 7)
                    }
                }
            }
        }
        .padding(.vertical, 3)
        .contentShape(Rectangle())
    }

    private func syncColor(for agent: String) -> Color {
        switch agent {
        case "codex": return .purple
        case "cursor": return .blue
        case "claude_code": return .orange
        case "copilot": return .green
        case "windsurf": return .teal
        default: return .gray
        }
    }
}
