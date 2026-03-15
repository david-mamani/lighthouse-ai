#!/usr/bin/env python3
"""Environment verification script for Lighthouse AI.
Run this to confirm all prerequisites are met before starting development."""

import sys
import os
import subprocess
import shutil

def check(name, condition, fix_hint=""):
    status = "✅" if condition else "❌"
    print(f"  {status} {name}")
    if not condition and fix_hint:
        print(f"     💡 Fix: {fix_hint}")
    return condition

def main():
    print("\n🔍 Lighthouse AI — Environment Check\n")
    print("=" * 50)
    all_ok = True

    # Python version
    print("\n📦 Runtime:")
    py_ok = sys.version_info >= (3, 11)
    all_ok &= check(
        f"Python version: {sys.version.split()[0]} (need >= 3.11)",
        py_ok,
        "Install Python 3.11+ from https://www.python.org/downloads/"
    )

    # Docker
    print("\n🐳 Docker:")
    docker_installed = shutil.which("docker") is not None
    all_ok &= check(
        "Docker installed",
        docker_installed,
        "Install Docker Desktop from https://www.docker.com/products/docker-desktop/"
    )
    if docker_installed:
        try:
            result = subprocess.run(
                ["docker", "info"], capture_output=True, timeout=10
            )
            docker_running = result.returncode == 0
        except Exception:
            docker_running = False
        all_ok &= check(
            "Docker daemon running",
            docker_running,
            "Start Docker Desktop"
        )

    # gcloud
    print("\n☁️  Google Cloud CLI:")
    gcloud_installed = shutil.which("gcloud") is not None
    all_ok &= check(
        "gcloud CLI installed",
        gcloud_installed,
        "Install from https://cloud.google.com/sdk/docs/install"
    )
    if gcloud_installed:
        try:
            result = subprocess.run(
                ["gcloud", "auth", "list", "--format=value(account)"],
                capture_output=True, text=True, timeout=10
            )
            gcloud_authed = bool(result.stdout.strip())
        except Exception:
            gcloud_authed = False
        all_ok &= check(
            "gcloud authenticated",
            gcloud_authed,
            "Run: gcloud auth login"
        )
        try:
            result = subprocess.run(
                ["gcloud", "config", "get-value", "project"],
                capture_output=True, text=True, timeout=10
            )
            project = result.stdout.strip()
            has_project = bool(project) and project != "(unset)"
        except Exception:
            has_project = False
            project = ""
        all_ok &= check(
            f"gcloud project set: {project or '(not set)'}",
            has_project,
            "Run: gcloud config set project YOUR_PROJECT_ID"
        )

    # Git
    print("\n📂 Git:")
    git_installed = shutil.which("git") is not None
    all_ok &= check(
        "Git installed",
        git_installed,
        "Install from https://git-scm.com/download/win"
    )

    # Environment variables
    print("\n🔑 Environment Variables:")
    from dotenv import load_dotenv
    env_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")
    if os.path.exists(env_file):
        load_dotenv(env_file)
        check("✓ .env file found", True)
    else:
        check(".env file found", False, "Copy .env.example to .env and fill in values")
        all_ok = False

    required_vars = [
        ("GCP_PROJECT_ID", "Google Cloud Console → Project selector"),
        ("GCP_REGION", "Recommended: us-central1"),
        ("GEMINI_API_KEY", "https://aistudio.google.com/apikey"),
    ]
    for var, hint in required_vars:
        val = os.environ.get(var, "")
        is_set = bool(val) and val not in ("your-project-id-here", "your-gemini-api-key-here")
        all_ok &= check(f"{var} is set", is_set, f"Set in .env — get from: {hint}")

    # Summary
    print("\n" + "=" * 50)
    if all_ok:
        print("🎉 All checks passed! You're ready to start building.\n")
    else:
        print("⚠️  Some checks failed. Fix the issues above before proceeding.\n")

    return 0 if all_ok else 1

if __name__ == "__main__":
    sys.exit(main())
