import sys
import os
import hashlib


# INIT
def init():
    if os.path.exists(".jit"):
        print("Repo already Exists")
        return

    os.makedirs(".jit/objects")
    os.makedirs(".jit/refs")

    print("Initialized empty jit repo in .jit/")


# HASH
def hash_object(file_path):
    # read file in binary mode
    with open(file_path, "rb") as f:
        content = f.read()

    # computing SHA-1 hash
    sha1 = hashlib.sha1(content).hexdigest()

    # store the file in .jit/objects/ with the hash as filename
    obj_path = os.path.join(".jit", "objects", sha1)
    if not os.path.exists(obj_path):
        with open(obj_path, "wb") as f:
            f.write(content)

    print(f"Stored {file_path} as object {sha1}")
    return sha1


# ADD
def add(file_path):
    # make sure .jit exit (jit init)
    if not os.path.exists(".jit"):
        print("Not a jit repo (run jit init first)")
        return

    # ADD ALL THE FILES WITH .
    if file_path == ".":
        for root, dirs, files in os.walk("."):
            # skip the .jit folder OFCOURSE

            if ".jit" in root:
                continue

            for file in files:
                full_path = os.path.join(root, file)

                if not os.path.isfile(full_path):
                    continue

                sha = hash_object(full_path)

                index_path = os.path.join(".jit", "index")
                with open(index_path, "a") as index_file:
                    index_file.write(f"{sha} {full_path}\n")

        print("Added all files")
        return

    # hash the file(stores in obj)
    sha = hash_object(file_path)

    # add to index(staging)
    index_path = os.path.join(".jit", "index")
    with open(index_path, "a") as index_file:
        index_file.write(f"{sha} {file_path}\n")


def commit(message):
    if not os.path.exists(".jit"):
        print("No jit repo (run jit init)")
        return

    index_path = os.path.join(".jit", "index")
    if not os.path.exists(index_path):
        print("Nothing to commit!")
        return

    # build tree obj from index
    with open(index_path, "r") as f:
        entries = f.readlines()

    tree_content = ""
    for entry in entries:
        sha, path = entry.strip().split(" ", 1)
        tree_content += f"{sha} {path}\n"

    # hash tre
    tree_hash = hashlib.sha1(tree_content.encode()).hexdigest()
    tree_path = os.path.join(".jit", "objects", tree_hash)
    with open(tree_path, "w") as f:
        f.write(tree_content)

    # parent commit
    head_path = os.path.join(".jit", "HEAD")
    parent = None
    if os.path.exists(head_path):
        with open(head_path, "r") as f:
            parent = f.read().strip()

    # create commit obj
    commit_content = f"tree {tree_hash}\n"
    if parent:
        commit_content += f"parent {parent}\n"
    commit_content += f"message {message}\n"

    commit_hash = hashlib.sha1(commit_content.encode()).hexdigest()
    commit_path = os.path.join(".jit", "objects", commit_hash)
    with open(commit_path, "w") as f:
        f.write(commit_content)

    # update HEAD
    with open(head_path, "w") as f:
        f.write(commit_hash)

    # clear staging
    open(index_path, "w").close()
    print(f"[{commit_hash[:7]}] {message}")


def log():
    head_path = os.path.join(".jit", "HEAD")
    if not os.path.exists(head_path):
        return
    commit_hash = open(head_path).read().strip()

    while commit_hash:
        commit_path = os.path.join(".jit", "objects", commit_hash)
        if not os.path.exists(commit_path):
            print(f"commit obj {commit_hash} not found")
            return

        with open(commit_path, "r") as f:
            lines = f.readlines()

        # tree = None
        parent = None
        message = ""

        for line in lines:
            # if line.startswith("tree "):
            #     tree = line[5:].strip()
            if line.startswith("parent "):
                parent = line[7:].strip()
            elif line.startswith("message "):
                message = line[8:].strip()

        print(f"commit {commit_hash[:7]}\n    {message}\n")
        commit_hash = parent  # move to previous commit


def checkout(commit_hash, file_name):
    # support short hashes
    all_objects = os.listdir(".jit/objects")
    matches = [h for h in all_objects if h.startswith(commit_hash)]
    if not matches:
        print("Commit not found!")
        return
    commit_hash = matches[0]  # pick the first match

    commit_path = os.path.join(".jit", "objects", commit_hash)

    # read commit object
    with open(commit_path, "r") as f:
        lines = f.readlines()

    tree_hash = None
    for line in lines:
        if line.startswith("tree "):
            tree_hash = line[5:].strip()
            break

    if not tree_hash:
        print("Tree not found in commit!")
        return

    # read tree
    tree_path = os.path.join(".jit", "objects", tree_hash)
    with open(tree_path, "r") as f:
        entries = f.readlines()

    for entry in entries:
        sha, path = entry.strip().split(" ", 1)
        if path == file_name:
            obj_path = os.path.join(".jit", "objects", sha)
            # restore file content
            with open(obj_path, "rb") as obj_f, open(file_name, "wb") as f_out:
                f_out.write(obj_f.read())
            print(f"{file_name} restored from commit {commit_hash[:7]}")
            return

    print(f"{file_name} not found in commit {commit_hash[:7]}")


def main():
    if len(sys.argv) < 2:
        print("please provide a command")
        return

    command = sys.argv[1]

    if command == "init":
        init()
    elif command == "hash-object":
        file_path = sys.argv[2]
        hash_object(file_path)
    elif command == "add":
        if len(sys.argv) < 3:
            print("please provide a file path")
            return
        add(sys.argv[2])
    elif command == "commit":
        if len(sys.argv) < 3:
            print("Please provide a commit message")
            return
        message = sys.argv[2]
        commit(message)
    elif command == "log":
        log()
    elif command == "checkout":
        if len(sys.argv) < 4:
            print("Usage: jit checkout <commit_hash> <file>")
        else:
            checkout(sys.argv[2], sys.argv[3])
    else:
        print("Unknown command!")


main()
