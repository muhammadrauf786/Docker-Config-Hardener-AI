import argparse
import json
import os
import re
import sys

try:
    import openai
except ImportError:
    openai = None

def analyze_dockerfile(filepath: str) -> list:
    findings = []
    has_user_directive = False
    
    with open(filepath, 'r') as f:
        lines = f.readlines()
        
    for i, line in enumerate(lines, 1):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
            
        if line.startswith('USER'):
            has_user_directive = True
            if 'root' in line.lower() or '0' in line:
                findings.append(f"Line {i}: Container runs as root ({line})")
                
        if line.startswith('EXPOSE'):
            # Just an info finding, but can be a security risk if exposing internal ports publicly
            findings.append(f"Line {i}: Exposing port ({line}). Ensure this is intentional.")
            
    if not has_user_directive:
        findings.append("Global: Missing USER directive. Container will run as root by default.")
        
    return findings

def ai_generate_remediation(dockerfile_content: str, findings: list) -> str:
    if not openai:
        return "OpenAI not installed. Remediation skipped."
        
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return "OPENAI_API_KEY not set. Remediation skipped."

    openai.api_key = api_key
    
    prompt = f"""Review the following Dockerfile and the associated security findings.
Generate a hardened version of the Dockerfile (e.g., adding a non-root user, multi-stage builds if applicable).
Provide ONLY the corrected Dockerfile content in your response, no markdown blocks.

Findings:
{json.dumps(findings)}

Original Dockerfile:
{dockerfile_content}
"""
    
    try:
        response = openai.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a DevSecOps engineer."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=400
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"AI Error: {str(e)}"

def main():
    parser = argparse.ArgumentParser(description="Docker Config Hardener AI")
    parser.add_argument("--file", type=str, required=True, help="Path to Dockerfile")
    args = parser.parse_args()

    if not os.path.exists(args.file):
        print(f"Error: {args.file} not found.")
        sys.exit(1)

    print(f"[*] Analyzing {args.file} for misconfigurations...")
    findings = analyze_dockerfile(args.file)
    
    with open(args.file, 'r') as f:
        content = f.read()

    if not findings:
        print("[+] No basic misconfigurations found (e.g. root user).")
    else:
        print(f"[!] Found {len(findings)} issues. Requesting AI Remediation...")
        remediation = ai_generate_remediation(content, findings)
        
        report = {
            "file": args.file,
            "findings": findings,
            "ai_hardened_dockerfile": remediation
        }
        print("\n--- Hardening Report ---")
        print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
