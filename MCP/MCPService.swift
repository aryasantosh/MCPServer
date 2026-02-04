//
//  MCPService.swift
//  MCP
//
//  Service layer for MCP server communication
//

import Foundation

@MainActor
class MCPService: ObservableObject {
    @Published var isConnected = false
    @Published var lastError: String?
    @Published var isLoading = false
    
    private var process: Process?
    private var inputPipe: Pipe?
    private var outputPipe: Pipe?
    
    private let serverPath: String
    
    init(serverPath: String = "") {
        // Default to bundled server or user-specified path
        self.serverPath = serverPath.isEmpty ? Self.defaultServerPath() : serverPath
    }
    
    static func defaultServerPath() -> String {
        // Try to find server relative to app bundle or use absolute path
        let possiblePaths = [
            Bundle.main.bundlePath + "/../mcp-server/server.py",
            NSHomeDirectory() + "/Desktop/projects sample/MCP/mcp-server/server.py",
            "/Users/admin/Desktop/projects sample/MCP/mcp-server/server.py"
        ]
        
        for path in possiblePaths {
            if FileManager.default.fileExists(atPath: path) {
                return path
            }
        }
        return possiblePaths.last!
    }
    
    func connect() async throws {
        guard !isConnected else { return }
        
        process = Process()
        inputPipe = Pipe()
        outputPipe = Pipe()
        
        process?.executableURL = URL(fileURLWithPath: "/usr/bin/python3")
        process?.arguments = [serverPath]
        process?.standardInput = inputPipe
        process?.standardOutput = outputPipe
        process?.standardError = FileHandle.nullDevice
        
        do {
            try process?.run()
            isConnected = true
            lastError = nil
        } catch {
            lastError = "Failed to start MCP server: \(error.localizedDescription)"
            throw error
        }
    }
    
    func disconnect() {
        process?.terminate()
        process = nil
        inputPipe = nil
        outputPipe = nil
        isConnected = false
    }
    
    // MARK: - Tool Methods
    
    func readFile(path: String, encoding: String = "utf-8") async throws -> MCPResponse {
        try await callTool("read_file", params: ["path": path, "encoding": encoding])
    }
    
    func writeFile(path: String, content: String, append: Bool = false) async throws -> MCPResponse {
        try await callTool("write_file", params: ["path": path, "content": content, "append": append])
    }
    
    func listDirectory(path: String, recursive: Bool = false, maxDepth: Int = 3) async throws -> MCPResponse {
        try await callTool("list_directory", params: ["path": path, "recursive": recursive, "max_depth": maxDepth])
    }
    
    func deleteFile(path: String, force: Bool = false) async throws -> MCPResponse {
        try await callTool("delete_file", params: ["path": path, "force": force])
    }
    
    func copyFile(source: String, destination: String) async throws -> MCPResponse {
        try await callTool("copy_file", params: ["source": source, "destination": destination])
    }
    
    func moveFile(source: String, destination: String) async throws -> MCPResponse {
        try await callTool("move_file", params: ["source": source, "destination": destination])
    }
    
    func getFileInfo(path: String) async throws -> MCPResponse {
        try await callTool("get_file_info", params: ["path": path])
    }
    
    func searchFiles(directory: String, pattern: String, fileType: String = "all") async throws -> MCPResponse {
        try await callTool("search_files", params: ["directory": directory, "pattern": pattern, "file_type": fileType])
    }
    
    func runCommand(command: String, cwd: String? = nil, timeout: Int = 60) async throws -> MCPResponse {
        var params: [String: Any] = ["command": command, "timeout": timeout]
        if let cwd = cwd { params["cwd"] = cwd }
        return try await callTool("run_command", params: params)
    }
    
    func gitStatus(repoPath: String = ".") async throws -> MCPResponse {
        try await callTool("git_status", params: ["repo_path": repoPath])
    }
    
    func gitLog(repoPath: String = ".", limit: Int = 10) async throws -> MCPResponse {
        try await callTool("git_log", params: ["repo_path": repoPath, "limit": limit])
    }
    
    func analyzeProject(rootPath: String = ".") async throws -> MCPResponse {
        try await callTool("analyze_project", params: ["root_path": rootPath])
    }
    
    // MARK: - Private
    
    private func callTool(_ tool: String, params: [String: Any]) async throws -> MCPResponse {
        guard isConnected, let inputPipe = inputPipe, let outputPipe = outputPipe else {
            throw MCPError.notConnected
        }
        
        isLoading = true
        defer { isLoading = false }
        
        let codableParams = params.mapValues { AnyCodable($0) }
        let request = MCPRequest(tool: tool, params: codableParams)
        
        let encoder = JSONEncoder()
        var data = try encoder.encode(request)
        data.append(contentsOf: "\n".utf8)
        
        inputPipe.fileHandleForWriting.write(data)
        
        // Read response
        let responseData = outputPipe.fileHandleForReading.availableData
        
        guard !responseData.isEmpty else {
            throw MCPError.emptyResponse
        }
        
        let decoder = JSONDecoder()
        let response = try decoder.decode(MCPResponse.self, from: responseData)
        
        if let error = response.error {
            lastError = error
            throw MCPError.serverError(error)
        }
        
        return response
    }
}

enum MCPError: LocalizedError {
    case notConnected
    case emptyResponse
    case serverError(String)
    
    var errorDescription: String? {
        switch self {
        case .notConnected: return "Not connected to MCP server"
        case .emptyResponse: return "Empty response from server"
        case .serverError(let msg): return msg
        }
    }
}
