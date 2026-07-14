import SwiftUI

struct SettingsView: View {
    @EnvironmentObject var appState: AppState

    var body: some View {
        TabView {
            GeneralSettingsView()
                .tabItem { Label("通用", systemImage: "gearshape") }

            AgentSettingsView()
                .environmentObject(appState)
                .tabItem { Label("Agent", systemImage: "cpu") }

            DoctorView()
                .environmentObject(appState)
                .tabItem { Label("健康", systemImage: "stethoscope") }
        }
        .frame(width: 480, height: 320)
    }
}

struct GeneralSettingsView: View {
    var body: some View {
        Form {
            Section {
                HStack {
                    Text("skill-housekeeper")
                        .font(.system(size: 13, weight: .semibold))
                    Spacer()
                    Text("v0.1.0")
                        .foregroundStyle(.secondary)
                }
                HStack {
                    Text("数据库")
                        .font(.system(size: 12))
                    Spacer()
                    Text("~/.skill-housekeeper/skill-housekeeper.db")
                        .font(.system(size: 11, design: .monospaced))
                        .foregroundStyle(.tertiary)
                }
            } header: {
                Text("关于")
            }
        }
        .formStyle(.grouped)
    }
}

struct AgentSettingsView: View {
    @EnvironmentObject var appState: AppState

    var body: some View {
        Form {
            Section {
                ForEach(appState.agents) { agent in
                    HStack {
                        Circle()
                            .fill(agent.is_detected ? Color.green : Color.secondary.opacity(0.3))
                            .frame(width: 8, height: 8)
                        Text(agent.display_name)
                            .font(.system(size: 13))
                        Spacer()
                        Text(agent.is_detected ? "已检测" : "未安装")
                            .font(.system(size: 11))
                            .foregroundStyle(.secondary)
                        Toggle("", isOn: Binding(
                            get: { agent.enabled },
                            set: { _ in }
                        ))
                        .disabled(!agent.is_detected)
                    }
                }
            } header: {
                Text("已注册 Agent")
            }
        }
        .formStyle(.grouped)
    }
}

struct DoctorView: View {
    @EnvironmentObject var appState: AppState

    var body: some View {
        VStack(spacing: 16) {
            if let report = appState.doctorReport {
                VStack(alignment: .leading, spacing: 8) {
                    ForEach(report.checks, id: \.name) { check in
                        HStack {
                            Image(systemName: check.status == "ok"
                                  ? "checkmark.circle.fill"
                                  : (check.status == "warn" ? "exclamationmark.triangle.fill" : "xmark.circle.fill"))
                                .foregroundStyle(check.status == "ok" ? .green : (check.status == "warn" ? .yellow : .red))
                            Text(check.name)
                                .font(.system(size: 13))
                            Spacer()
                            if let msg = check.message {
                                Text(msg)
                                    .font(.system(size: 11))
                                    .foregroundStyle(.secondary)
                            }
                        }
                    }
                }
                .padding()

                Text(report.summary)
                    .font(.system(size: 12, weight: .medium))
                    .foregroundStyle(.secondary)
            } else {
                ProgressView()
            }

            Button("运行健康检查") { appState.runDoctor() }
                .buttonStyle(.borderedProminent)
                .controlSize(.small)
        }
        .padding()
    }
}
