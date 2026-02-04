//
//  ContentView.swift
//  MCP
//
//  Main view for MCP client app
//

import SwiftUI

struct ContentView: View {
    @StateObject private var mcpService = MCPService()
    @State private var selectedTab = 0
    @State private var currentPath = NSHomeDirectory()
    @State private var directoryItems: [DirectoryItem] = []
    @State private var fileContent = ""
    @State private var commandOutput = ""
    @State private var commandInput = ""
    @State private var gitChanges: [GitChange] = []
    @State private var gitCommits: [GitCommit] = []
    @State private var projectStats: ProjectStats?
    @State private var searchPattern = "*.swift"
    @State private var searchResults: [FileMatch] = []
    
    var body: some View {
        NavigationSplitView {
            List {
                Section("Connection") {
                    HStack {
                        Circle()
                            .fill(mcpService.isConnected ? .green : .red)
                            .frame(width: 10, height: 10)
                        Text(mcpService.isConnected ? "Connected" : "Disconnected")
                        Spacer()
                        Button(mcpService.isConnected ? "Disconnect" : "Connect") {
                            Task {
                                if mcpService.isConnected {
                                    mcpService.disconnect()
                                } else {
                                    try? await mcpService.connect()
                                }
                            }
                        }
                        .buttonStyle(.bordered)
                    }
                }
                
                Section("Tools") {
                    NavigationLink(value: "files") {
                        Label("File Browser", systemImage: "folder")
                    }
                    NavigationLink(value: "terminal") {
                        Label("Terminal", systemImage: "terminal")
                    }
                    NavigationLink(value: "git") {
                        Label("Git", systemImage: "arrow.triangle.branch")
                    }
                    NavigationLink(value: "search") {
                        Label("Search", systemImage: "magnifyingglass")
                    }
                    NavigationLink(value: "analyze") {
                        Label("Project Analysis", systemImage: "chart.bar")
                    }
                }
                
                if let error = mcpService.lastError {
                    Section("Error") {
                        Text(error)
                            .foregroundColor(.red)
                            .font(.caption)
                    }
                }
            }
            .navigationTitle("MCP Client")
        } detail: {
            NavigationStack {
                FileBrowserView(
                    mcpService: mcpService,
                    currentPath: $currentPath,
                    items: $directoryItems,
                    fileContent: $fileContent
                )
            }
        }
        .task {
            try? await mcpService.connect()
        }
    }
}

// MARK: - File Browser View

struct FileBrowserView: View {
    @ObservedObject var mcpService: MCPService
    @Binding var currentPath: String
    @Binding var items: [DirectoryItem]
    @Binding var fileContent: String
    @State private var selectedFile: DirectoryItem?
    
    var body: some View {
        VStack {
            HStack {
                TextField("Path", text: $currentPath)
                    .textFieldStyle(.roundedBorder)
                Button("Go") {
                    Task { await loadDirectory() }
                }
                .buttonStyle(.bordered)
            }
            .padding(.horizontal)
            
            if mcpService.isLoading {
                ProgressView()
            } else {
                List(items) { item in
                    HStack {
                        Image(systemName: item.type == "directory" ? "folder.fill" : "doc.fill")
                            .foregroundColor(item.type == "directory" ? .blue : .gray)
                        VStack(alignment: .leading) {
                            Text(item.name)
                                .font(.body)
                            if let size = item.size {
                                Text(formatSize(size))
                                    .font(.caption)
                                    .foregroundColor(.secondary)
                            }
                        }
                        Spacer()
                    }
                    .contentShape(Rectangle())
                    .onTapGesture {
                        if item.type == "directory" {
                            currentPath = item.path
                            Task { await loadDirectory() }
                        } else {
                            Task { await loadFile(item.path) }
                        }
                    }
                }
            }
            
            if !fileContent.isEmpty {
                Divider()
                ScrollView {
                    Text(fileContent)
                        .font(.system(.body, design: .monospaced))
                        .frame(maxWidth: .infinity, alignment: .leading)
                        .padding()
                }
                .frame(height: 200)
                .background(Color(.systemGray6))
            }
        }
        .navigationTitle("Files")
        .task {
            await loadDirectory()
        }
    }
    
    func loadDirectory() async {
        guard mcpService.isConnected else { return }
        do {
            let response = try await mcpService.listDirectory(path: currentPath)
            items = response.items ?? []
        } catch {
            print("Error loading directory: \(error)")
        }
    }
    
    func loadFile(_ path: String) async {
        guard mcpService.isConnected else { return }
        do {
            let response = try await mcpService.readFile(path: path)
            fileContent = response.content ?? ""
        } catch {
            print("Error loading file: \(error)")
        }
    }
    
    func formatSize(_ bytes: Int) -> String {
        let formatter = ByteCountFormatter()
        formatter.countStyle = .file
        return formatter.string(fromByteCount: Int64(bytes))
    }
}

#Preview {
    ContentView()
}
