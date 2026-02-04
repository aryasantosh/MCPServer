//
//  MCPClient.swift
//  MCP
//
//  MCP Client for communicating with the Python MCP server
//

import Foundation

// MARK: - MCP Request/Response Models

struct MCPRequest: Codable {
    let tool: String
    let params: [String: AnyCodable]
}

struct MCPResponse: Codable {
    let success: Bool?
    let error: String?
    let content: String?
    let path: String?
    let size: Int?
    let items: [DirectoryItem]?
    let count: Int?
    let changes: [GitChange]?
    let commits: [GitCommit]?
    let stats: ProjectStats?
    let matches: [FileMatch]?
    let stdout: String?
    let stderr: String?
    let returncode: Int?
}

struct DirectoryItem: Codable, Identifiable {
    var id: String { path }
    let name: String
    let type: String
    let path: String
    let size: Int?
    let depth: Int?
}

struct GitChange: Codable, Identifiable {
    var id: String { file }
    let status: String
    let file: String
}

struct GitCommit: Codable, Identifiable {
    var id: String { hash }
    let hash: String
    let message: String
}

struct ProjectStats: Codable {
    let total_files: Int
    let total_dirs: Int
    let file_types: [String: Int]
    let total_size: Int
}

struct FileMatch: Codable, Identifiable {
    var id: String { path }
    let path: String
    let name: String
    let type: String
}

// MARK: - AnyCodable for flexible params

struct AnyCodable: Codable {
    let value: Any
    
    init(_ value: Any) {
        self.value = value
    }
    
    init(from decoder: Decoder) throws {
        let container = try decoder.singleValueContainer()
        if let string = try? container.decode(String.self) {
            value = string
        } else if let int = try? container.decode(Int.self) {
            value = int
        } else if let bool = try? container.decode(Bool.self) {
            value = bool
        } else if let double = try? container.decode(Double.self) {
            value = double
        } else {
            value = ""
        }
    }
    
    func encode(to encoder: Encoder) throws {
        var container = encoder.singleValueContainer()
        if let string = value as? String {
            try container.encode(string)
        } else if let int = value as? Int {
            try container.encode(int)
        } else if let bool = value as? Bool {
            try container.encode(bool)
        } else if let double = value as? Double {
            try container.encode(double)
        }
    }
}
