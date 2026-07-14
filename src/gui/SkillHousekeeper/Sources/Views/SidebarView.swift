import SwiftUI

struct SidebarView: View {
    @EnvironmentObject var appState: AppState

    var body: some View {
        List(selection: $appState.selectedSidebar) {
            Section {
                ForEach(SidebarItem.allCases) { item in
                    Label(item.rawValue, systemImage: item.icon)
                        .tag(item)
                        .symbolRenderingMode(.hierarchical)
                }
            } header: {
                HStack {
                    Image(systemName: "house.fill")
                        .font(.system(size: 14))
                    Text("skill-housekeeper")
                        .font(.system(size: 12, weight: .semibold))
                        .foregroundStyle(.secondary)
                }
                .padding(.bottom, 4)
            }

            Section("Agent") {
                ForEach(appState.agents) { agent in
                    HStack {
                        Image(systemName: agent.is_detected ? "checkmark.circle.fill" : "circle")
                            .foregroundStyle(agent.is_detected ? .green : .secondary)
                            .font(.system(size: 12))
                        Text(agent.display_name)
                            .font(.system(size: 13))
                        Spacer()
                        Text(agent.sync_mode == "symlink" ? "🔗" : "📋")
                            .font(.system(size: 10))
                    }
                    .padding(.vertical, 2)
                }
            }
        }
        .listStyle(.sidebar)
        .safeAreaInset(edge: .bottom) {
            HStack {
                Button(action: { appState.refresh() }) {
                    Image(systemName: "arrow.clockwise")
                }
                .buttonStyle(.plain)
                .help("刷新")
                .keyboardShortcut("r", modifiers: .command)

                Spacer()

                Button(action: { appState.runDoctor() }) {
                    Image(systemName: "stethoscope")
                }
                .buttonStyle(.plain)
                .help("健康检查")
            }
            .padding(.horizontal, 12)
            .padding(.vertical, 8)
            .font(.system(size: 14))
        }
    }
}
