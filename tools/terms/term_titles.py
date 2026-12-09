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
    "gob": "gob", "gpu": "GPU", "helmv3": "Helm v3", "iac": "IaC", "ilm": "ILM", "java8": "Java 8", "jinga2": "Jinja2",
    "jmx": "JMX", "journalctl": "journalctl", "js": "JS", "junit": "JUnit", "k3d": "k3d", "k8s": "K8s",
    "knn": "KNN", "kubeadm": "kubeadm", "ladhak": "Ladakh", "ladkah": "Ladakh", "langchain": "LangChain",
    "languagemodels": "Language models", "llm": "LLM", "mcp": "MCP", "metricbeats": "Metricbeat",
    "metricserver": "Metrics Server", "mitre": "MITRE", "ml": "ML", "multicontainer": "Multi-container",
    "nameref": "nameref", "networkpolicy": "NetworkPolicy", "nginx": "NGINX", "nil": "nil", "nvidia": "NVIDIA",
    "oauth": "OAuth", "openldap": "OpenLDAP", "osv": "OSV", "owasp": "OWASP", "pat": "PAT", "pcidss": "PCI DSS",
    "pkcs12": "PKCS #12", "pki": "PKI", "plaground": "Playground", "pqc": "PQC", "pv": "PV", "pvc": "PVC",
    "rag": "RAG", "rbac": "RBAC", "reactjs": "React", "regexp": "regexp", "regularexpression": "Regular expression",
    "rest": "REST", "rto": "RTO", "sast": "SAST", "scaledagile": "Scaled agile", "scm": "SCM", "sdlc": "SDLC",
    "sed": "sed", "serviceaccount": "ServiceAccount", "seuritypolicystructure": "Security policy structure",
    "siem": "SIEM", "sqlite": "SQLite", "ssdlc": "SSDLC", "ssh": "SSH", "ssh-key-gen": "ssh-keygen", "ssl": "SSL",
    "static-site": "Static site", "systemd": "systemd", "tls": "TLS", "try-catch": "try-catch", "v7-6": "v7.6",
    "v7.6": "v7.6", "vbox": "VirtualBox", "venv": "venv", "waf": "WAF", "waitgroup": "WaitGroup", "ws": "WS",
    "x509": "X.509", "xee": "XEE", "xxe": "XXE", "zero-trust": "Zero trust",
}

CATEGORIES = {"ai": "AI", "iac": "IaC", "ml": "ML", "ssdlc": "SSDLC"}


def write(taxonomy: str, titles: dict[str, str]) -> int:
    for term, title in titles.items():
        page = ROOT / taxonomy / term / "_index.md"
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(f'---\ntitle: "{title}"\n---\n', encoding="utf-8", newline="\n")
    return len(titles)


if __name__ == "__main__":
    n = write("tags", TAGS) + write("categories", CATEGORIES)
    print(f"wrote {n} term pages under {ROOT}")
