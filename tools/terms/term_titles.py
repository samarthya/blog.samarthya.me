"""Give tags and categories their proper names on the site.

Hugo shows a term by capitalising its first letter, so "tls" becomes "Tls" and "github" becomes "Github". A term page,
content/<taxonomy>/<term>/_index.md with a title, overrides that; the badges on posts and cards use the same title.

Only terms whose automatic name is wrong are listed. After adding a tag that is an acronym, a product with its own
spelling, or a lowercase command, add it here and run:

    python -I tools/terms/term_titles.py

The script writes one _index.md per term and leaves every other file alone. URLs (/tags/tls/) don't change.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "content"

TAGS = {
    "ai": "AI", "apis": "APIs", "appsec": "AppSec", "ba": "BA", "bhagwatgeeta": "Bhagwat Geeta",
    "businessagility": "Business agility", "cd": "CD", "certmanager": "cert-manager", "ci": "CI", "cism": "CISM",
    "cissp": "CISSP", "cni": "CNI", "commandline": "Command line", "configmap": "ConfigMap", "css": "CSS",
    "cuda": "CUDA", "curl": "curl", "cve": "CVE", "dast": "DAST", "data-analytics": "Data analytics",
    "datamining": "Data mining", "db": "DB", "devops": "DevOps", "dns": "DNS", "drivinglicense": "Driving licence",
    "ecs": "ECS", "fmt": "fmt", "fprintf": "fprintf", "fs": "fs", "gcp": "GCP", "genai": "GenAI", "github": "GitHub",
    "gob": "gob", "gpu": "GPU", "helmv3": "Helm v3", "iac": "IaC", "ilm": "ILM", "java8": "Java 8",
    "jmx": "JMX", "journalctl": "journalctl", "js": "JS", "junit": "JUnit", "k3d": "k3d", "k8s": "K8s",
    "knn": "KNN", "kubeadm": "kubeadm", "langchain": "LangChain",
    "languagemodels": "Language models", "llm": "LLM", "mcp": "MCP", "metricbeats": "Metricbeat",
    "metricserver": "Metrics Server", "mitre": "MITRE", "ml": "ML", "multicontainer": "Multi-container",
    "nameref": "nameref", "networkpolicy": "NetworkPolicy", "nginx": "NGINX", "nil": "nil", "nvidia": "NVIDIA",
    "oauth": "OAuth", "openldap": "OpenLDAP", "osv": "OSV", "owasp": "OWASP", "pat": "PAT", "pcidss": "PCI DSS",
    "pkcs12": "PKCS #12", "pki": "PKI", "pqc": "PQC", "pv": "PV", "pvc": "PVC",
    "rag": "RAG", "rbac": "RBAC", "reactjs": "React", "regexp": "regexp", "regularexpression": "Regular expression",
    "rest": "REST", "rto": "RTO", "sast": "SAST", "scaledagile": "Scaled agile", "scm": "SCM", "sdlc": "SDLC",
    "sed": "sed", "serviceaccount": "ServiceAccount",
    "siem": "SIEM", "sqlite": "SQLite", "ssdlc": "SSDLC", "ssh": "SSH", "ssh-key-gen": "ssh-keygen", "ssl": "SSL",
    "static-site": "Static site", "systemd": "systemd", "tls": "TLS", "try-catch": "try-catch",
    "v7.6": "v7.6", "vbox": "VirtualBox", "venv": "venv", "waf": "WAF", "waitgroup": "WaitGroup", "ws": "WS",
    "x509": "X.509", "xee": "XEE", "xxe": "XXE", "zero-trust": "Zero trust",
}

CATEGORIES = {"ml": "ML", "ssdlc": "SSDLC"}

# Misspelled or duplicate tags merged into another, and categories that only repeated a tag. Their old addresses
# redirect to the tag that replaced them, so old links keep working. A bare name is an old tag; a path starting
# with "/" is any old address (here, emptied categories). Each target gets a term page with its title and redirects.
MERGED = {
    "ladakh": ("Ladakh", ["ladhak", "ladkah"]),
    "jinja2": ("Jinja2", ["jinga2"]),
    "kubernetes": ("Kubernetes", ["plaground"]),
    "security": ("Security", ["seuritypolicystructure"]),
    "v7.6": ("v7.6", ["v7-6"]),
    "ansible": ("Ansible", ["/categories/ansible/"]),
    "python": ("Python", ["/categories/python/"]),
    "ai": ("AI", ["/categories/ai/"]),
    "iac": ("IaC", ["/categories/iac/"]),
    "leadership": ("Leadership", ["/categories/leadership/"]),
}


def write(taxonomy: str, titles: dict[str, str], merged: dict | None = None) -> int:
    pages = {term: (title, []) for term, title in titles.items()}
    pages.update(merged or {})
    for term, (title, old) in pages.items():
        page = ROOT / taxonomy / term / "_index.md"
        page.parent.mkdir(parents=True, exist_ok=True)
        paths = [o if o.startswith("/") else f"/{taxonomy}/{o}/" for o in old]
        aliases = "".join(f"\n  - {p}" for p in paths)
        front = f'title: "{title}"\n' + (f"aliases:{aliases}\n" if old else "")
        page.write_text(f"---\n{front}---\n", encoding="utf-8", newline="\n")
    return len(pages)


if __name__ == "__main__":
    n = write("tags", TAGS, MERGED) + write("categories", CATEGORIES)
    print(f"wrote {n} term pages under {ROOT}")
