# JIT - A Minimal Git Implementation in Python

JIT is a lightweight version control system built from scratch in Python to understand how Git works internally.

It implements core concepts like:
- content-addressable storage
- staging area (index)
- commits with history tracking
- file-level rollback
- simple CLI interface

---

# 🚀 Features

- `jit init` → Initialize a repository
- `jit add <file>` → Stage a file
- `jit add .` → Stage all files recursively
- `jit commit "message"` → Create a snapshot of current project state
- `jit log` → View commit history
- `jit checkout <commit_hash> <file>` → Restore a specific file from a commit

---

# ⚙️ How It Works

JIT is inspired by Git's internal architecture:

### 1. Object Storage
Each file is stored using SHA-1 hashing:
