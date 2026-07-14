import SwiftUI

struct EmptyStateView: View {
    @EnvironmentObject var appState: AppState

    var body: some View {
        VStack(spacing: 16) {
            ZStack {
                Circle()
                    .fill(Color.blue.opacity(0.08))
                    .frame(width: 100, height: 100)
                Image(systemName: "shippingbox.fill")
                    .font(.system(size: 40))
                    .foregroundStyle(.blue.opacity(0.6))
            }

            VStack(spacing: 6) {
                Text("选择一个 Skill")
                    .font(.system(size: 16, weight: .medium))
                    .foregroundStyle(.secondary)
                Text("从左侧列表选择一个 skill 查看详情")
                    .font(.system(size: 12))
                    .foregroundStyle(.tertiary)
            }

            if appState.skills.isEmpty {
                VStack(spacing: 8) {
                    Text("快速开始")
                        .font(.system(size: 11, weight: .semibold))
                        .foregroundStyle(.secondary)
                        .padding(.top, 12)

                    Button(action: {}) {
                        Label("从 Finder 安装", systemImage: "folder.badge.plus")
                    }
                    .buttonStyle(.bordered)
                    .controlSize(.small)

                    Text("或拖拽 SKILL.md 目录到左侧列表")
                        .font(.system(size: 11))
                        .foregroundStyle(.tertiary)
                }
            }
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
        .background(VisualEffectView().ignoresSafeArea())
    }
}
