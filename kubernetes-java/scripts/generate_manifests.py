#!/usr/bin/env python3
"""Generate Kubernetes manifests for a Java application.

Usage:
    python generate_manifests.py --name order-service --image ghcr.io/org/order-service --version 0.1.0
"""
import argparse
import os

TEMPLATE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")


def parse_args():
    parser = argparse.ArgumentParser(description="K8s Manifest Generator for Java")
    parser.add_argument("--name", required=True, help="Service name")
    parser.add_argument("--image", required=True, help="Container image (without tag)")
    parser.add_argument("--version", default="0.1.0", help="Image version/tag")
    parser.add_argument("--namespace", default="default", help="Kubernetes namespace")
    parser.add_argument("--replicas", default="2", help="Number of replicas")
    parser.add_argument("--size", default="medium", choices=["small", "medium", "large"],
                        help="Resource sizing profile")
    parser.add_argument("--host", default="app.example.com", help="Ingress hostname")
    parser.add_argument("--output", default="./k8s", help="Output directory")
    return parser.parse_args()


SIZE_PROFILES = {
    "small":  {"cpu_req": "250m", "cpu_lim": "1000m", "mem_req": "256Mi", "mem_lim": "512Mi"},
    "medium": {"cpu_req": "500m", "cpu_lim": "2000m", "mem_req": "512Mi", "mem_lim": "1Gi"},
    "large":  {"cpu_req": "1000m", "cpu_lim": "4000m", "mem_req": "1Gi",  "mem_lim": "2Gi"},
}

MANIFESTS = [
    "deployment.yml",
    "service.yml",
    "configmap.yml",
    "secret.yml",
    "hpa.yml",
    "pdb.yml",
    "ingress.yml",
]


def render_template(template_path, replacements):
    with open(template_path, "r") as f:
        content = f.read()
    for key, value in replacements.items():
        content = content.replace(key, value)
    return content


def main():
    args = parse_args()
    profile = SIZE_PROFILES[args.size]

    replacements = {
        "{{SERVICE_NAME}}": args.name,
        "{{NAMESPACE}}": args.namespace,
        "{{IMAGE}}": args.image,
        "{{VERSION}}": args.version,
        "{{REPLICAS}}": args.replicas,
        "{{HOST}}": args.host,
        "{{CPU_REQUEST}}": profile["cpu_req"],
        "{{CPU_LIMIT}}": profile["cpu_lim"],
        "{{MEMORY_REQUEST}}": profile["mem_req"],
        "{{MEMORY_LIMIT}}": profile["mem_lim"],
    }

    os.makedirs(args.output, exist_ok=True)

    print(f"Generating K8s manifests for: {args.name}")
    print(f"  Namespace: {args.namespace}")
    print(f"  Image: {args.image}:{args.version}")
    print(f"  Size profile: {args.size}")
    print(f"  Output: {args.output}")
    print()

    for manifest in MANIFESTS:
        template_path = os.path.join(TEMPLATE_DIR, manifest)
        if not os.path.exists(template_path):
            print(f"  SKIP: {manifest} (template not found)")
            continue
        rendered = render_template(template_path, replacements)
        output_path = os.path.join(args.output, manifest)
        with open(output_path, "w") as f:
            f.write(rendered)
        print(f"  CREATED: {output_path}")

    # Generate kustomization.yaml
    kustomization = "apiVersion: kustomize.config.k8s.io/v1beta1\nkind: Kustomization\nresources:\n"
    for m in MANIFESTS:
        kustomization += f"  - {m}\n"
    kustomization += f"namespace: {args.namespace}\ncommonLabels:\n  app.kubernetes.io/name: {args.name}\n"
    kust_path = os.path.join(args.output, "kustomization.yaml")
    with open(kust_path, "w") as f:
        f.write(kustomization)
    print(f"  CREATED: {kust_path}")

    print(f"\nDone. Apply with: kubectl apply -k {args.output}")


if __name__ == "__main__":
    main()
