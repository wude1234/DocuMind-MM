from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from textwrap import dedent

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Flowable, PageBreak, Paragraph, Preformatted, SimpleDocTemplate, Spacer


PRODUCT_SPECS = [
    {
        "product": "Kubernetes",
        "prefix": "k8s",
        "source": "https://kubernetes.io/docs/",
        "topics": [
            ("cluster_installation", "Cluster Installation Readiness", "deployment", "cluster", "production cluster bootstrap", ["api server unavailable", "node NotReady"], ["kubeadm init", "kubectl get nodes", "container runtime status"], ["kubectl get nodes", "kubectl describe node", "journalctl -u kubelet"], ["node readiness", "control plane health"], "architecture"),
            ("pod_lifecycle", "Pod Lifecycle and CrashLoopBackOff", "troubleshooting", "pod", "Pod startup and restart triage", ["CrashLoopBackOff", "ImagePullBackOff"], ["container logs", "restart count", "readiness probe"], ["kubectl get pods", "kubectl describe pod", "kubectl logs --previous"], ["restart count", "exit code"], "pod_status"),
            ("service_networking", "Service Networking and Endpoint Checks", "networking", "service", "Service discovery and traffic routing", ["service has no endpoints", "connection refused"], ["selector labels", "endpoint slices", "targetPort"], ["kubectl get svc", "kubectl get endpointslice", "kubectl describe svc"], ["endpoint count", "service port"], "ports_table"),
            ("ingress_tls", "Ingress TLS and Routing", "networking", "ingress", "Ingress routing and TLS support", ["404 from ingress", "TLS handshake failure"], ["ingress class", "host rule", "secret name"], ["kubectl describe ingress", "kubectl get secret", "curl -vk"], ["HTTP status", "certificate expiry"], "flowchart"),
            ("storage_pvc", "Persistent Volume and PVC Pending", "storage", "persistent_volume", "PVC binding and storage class triage", ["PVC Pending", "volume mount failure"], ["storageClassName", "access mode", "capacity"], ["kubectl get pvc", "kubectl describe pvc", "kubectl get storageclass"], ["bound volume", "requested capacity"], "pod_status"),
            ("rbac_access", "RBAC Authorization Checks", "security", "rbac", "Service account and permission troubleshooting", ["forbidden error", "cannot list resource"], ["RoleBinding", "ClusterRole", "service account"], ["kubectl auth can-i", "kubectl get rolebinding", "kubectl describe clusterrole"], ["allowed verb", "namespace"], ""),
            ("configmap_secret", "ConfigMap and Secret Rollout", "configuration", "config", "Configuration delivery to workloads", ["stale config", "missing secret"], ["mounted path", "environment variable", "rollout restart"], ["kubectl get configmap", "kubectl get secret", "kubectl rollout restart"], ["resource version", "pod age"], ""),
            ("hpa_scaling", "HPA Scaling and Metrics", "scaling", "autoscaling", "Horizontal Pod Autoscaler support", ["HPA not scaling", "unknown metrics"], ["metrics-server", "target utilization", "current replicas"], ["kubectl get hpa", "kubectl top pods", "kubectl describe hpa"], ["CPU utilization", "replica count"], "dashboard"),
            ("node_pressure", "Node Pressure and Eviction", "operations", "node", "Node resource pressure and pod eviction", ["MemoryPressure", "DiskPressure"], ["allocatable resources", "eviction events", "image garbage collection"], ["kubectl describe node", "kubectl get events", "kubectl top node"], ["memory pressure", "disk pressure"], "dashboard"),
            ("dns_debug", "CoreDNS and Service DNS", "networking", "dns", "DNS resolution troubleshooting", ["DNS timeout", "service name not resolved"], ["CoreDNS pods", "resolv.conf", "namespace suffix"], ["kubectl get pods -n kube-system", "kubectl logs coredns", "nslookup"], ["DNS latency", "SERVFAIL count"], ""),
            ("job_cronjob", "Job and CronJob Failures", "operations", "batch", "Batch workload support", ["job backoff limit reached", "cron missed schedule"], ["active deadline", "backoffLimit", "schedule"], ["kubectl describe job", "kubectl get cronjob", "kubectl logs job"], ["failed pods", "last schedule time"], ""),
            ("upgrade_drain", "Node Drain and Cluster Upgrade", "upgrade", "cluster", "Upgrade and maintenance runbook", ["drain blocked", "pod disruption budget"], ["PDB", "cordon", "drain"], ["kubectl cordon", "kubectl drain", "kubectl get pdb"], ["unavailable pods", "node version"], "flowchart"),
        ],
    },
    {
        "product": "Helm",
        "prefix": "helm",
        "source": "https://helm.sh/docs/",
        "topics": [
            ("chart_install", "Chart Install and Release Verification", "deployment", "chart", "Helm release installation checks", ["release failed", "resources not created"], ["release name", "namespace", "rendered manifests"], ["helm install", "helm status", "kubectl get all"], ["release status", "resource count"], ""),
            ("values_override", "Values Override and Rendered Manifest", "configuration", "values", "values.yaml debugging", ["value not taking effect", "wrong image tag"], ["values precedence", "helm template", "effective values"], ["helm get values", "helm template", "helm upgrade --dry-run"], ["rendered value", "chart version"], ""),
            ("upgrade_rollback", "Helm Upgrade and Rollback", "upgrade", "release", "safe upgrade and rollback", ["upgrade failed", "rollback required"], ["revision", "history", "atomic flag"], ["helm history", "helm rollback", "helm upgrade --atomic"], ["revision number", "release status"], "flowchart"),
            ("dependency_update", "Chart Dependency Update", "deployment", "dependency", "chart dependency support", ["missing dependency", "subchart version mismatch"], ["Chart.lock", "dependency version", "repository URL"], ["helm dependency update", "helm dependency build", "helm repo update"], ["dependency version", "lock file"], ""),
            ("namespace_scope", "Helm Namespace and Ownership", "operations", "namespace", "namespace-scoped release triage", ["resource already exists", "wrong namespace"], ["release namespace", "owner annotation", "managed-by label"], ["helm list -A", "kubectl get resource -n", "kubectl describe"], ["namespace", "release name"], ""),
            ("hooks_jobs", "Helm Hooks and Job Cleanup", "operations", "hooks", "hook job troubleshooting", ["pre-install hook failed", "job not cleaned"], ["hook annotation", "delete policy", "job logs"], ["kubectl get jobs", "kubectl logs job", "helm get hooks"], ["hook phase", "job status"], ""),
        ],
    },
    {
        "product": "Docker",
        "prefix": "docker",
        "source": "https://docs.docker.com/",
        "topics": [
            ("compose_services", "Docker Compose Service Status", "deployment", "compose", "Compose-based service support", ["container exited", "dependency unhealthy"], ["service status", "healthcheck", "depends_on"], ["docker compose ps", "docker compose logs", "docker inspect"], ["health status", "exit code"], "pod_status"),
            ("container_logs", "Container Logs and Restart Policy", "troubleshooting", "container", "container restart triage", ["restart loop", "application exited"], ["restart policy", "exit code", "last logs"], ["docker logs", "docker inspect", "docker events"], ["restart count", "exit code"], ""),
            ("image_pull", "Image Pull and Registry Access", "deployment", "image", "image and registry troubleshooting", ["pull access denied", "manifest unknown"], ["image tag", "registry credentials", "platform architecture"], ["docker pull", "docker login", "docker manifest inspect"], ["image digest", "platform"], ""),
            ("network_ports", "Docker Network and Port Mapping", "networking", "network", "container networking checks", ["port unreachable", "wrong host binding"], ["published port", "container port", "network alias"], ["docker network inspect", "docker port", "curl"], ["host port", "container IP"], "ports_table"),
            ("volumes_data", "Docker Volumes and Persistent Data", "storage", "volume", "persistent volume support", ["data lost after restart", "permission denied"], ["volume mount", "host path", "container user"], ["docker volume ls", "docker inspect", "ls -la"], ["mount path", "UID/GID"], ""),
            ("resource_limits", "Container Resource Limits", "performance", "runtime", "CPU and memory limit checks", ["OOMKilled", "CPU throttling"], ["memory limit", "cpu quota", "cgroup stats"], ["docker stats", "docker inspect", "dmesg"], ["memory usage", "CPU percent"], "dashboard"),
        ],
    },
    {
        "product": "MinIO",
        "prefix": "minio",
        "source": "https://docs.min.io/",
        "topics": [
            ("deployment_distributed", "Distributed Object Storage Deployment", "deployment", "object_storage", "distributed MinIO deployment support", ["drive offline", "erasure set degraded"], ["server pool", "drive count", "endpoint list"], ["mc admin info", "mc admin trace", "journalctl"], ["drive online", "pool status"], "architecture"),
            ("s3_credentials", "S3 Access Key and Secret Key", "security", "credentials", "S3 credential troubleshooting", ["AccessDenied", "SignatureDoesNotMatch"], ["access key", "secret key", "policy", "endpoint"], ["mc alias set", "mc admin user info", "mc admin policy info"], ["policy name", "credential scope"], ""),
            ("bucket_policy", "Bucket Policy and Permissions", "security", "bucket", "bucket-level permission support", ["cannot read object", "write denied"], ["bucket policy", "prefix rule", "anonymous access"], ["mc anonymous get", "mc policy", "mc stat"], ["allowed action", "bucket name"], ""),
            ("lifecycle_retention", "Lifecycle and Retention Rules", "governance", "lifecycle", "object lifecycle support", ["objects not expired", "retention blocks delete"], ["lifecycle rule", "retention mode", "object lock"], ["mc ilm ls", "mc retention info", "mc legalhold info"], ["retention mode", "expiry rule"], ""),
            ("replication", "Bucket Replication and DR", "backup", "replication", "object storage replication support", ["replication lag", "remote target failed"], ["replication rule", "remote bucket", "bandwidth"], ["mc replicate ls", "mc admin replicate status", "mc mirror"], ["lag objects", "replication status"], "flowchart"),
            ("healing", "Object Healing and Drive Failure", "maintenance", "healing", "drive and object healing runbook", ["healing backlog", "drive replaced"], ["heal status", "drive path", "erasure parity"], ["mc admin heal", "mc admin info", "mc admin logs"], ["objects healed", "drive state"], "dashboard"),
            ("monitoring_metrics", "MinIO Metrics and Alerts", "observability", "metrics", "object storage observability", ["high S3 errors", "disk usage alert"], ["Prometheus endpoint", "bucket metrics", "drive metrics"], ["mc admin prometheus generate", "curl /minio/v2/metrics", "mc admin info"], ["S3 error rate", "disk usage"], "dashboard"),
        ],
    },
    {
        "product": "etcd",
        "prefix": "etcd",
        "source": "https://etcd.io/docs/",
        "topics": [
            ("cluster_health", "Cluster Health and Member Status", "operations", "cluster", "etcd health support", ["unhealthy member", "leader unavailable"], ["member list", "endpoint health", "quorum"], ["etcdctl endpoint health", "etcdctl member list", "etcdctl endpoint status"], ["leader", "raft term"], "architecture"),
            ("snapshot_restore", "Snapshot Backup and Restore", "backup", "snapshot", "disaster recovery runbook", ["data restore needed", "snapshot missing"], ["snapshot save", "revision", "restore data-dir"], ["etcdctl snapshot save", "etcdctl snapshot status", "etcdutl snapshot restore"], ["snapshot revision", "db size"], "flowchart"),
            ("defrag_compaction", "Defrag and Compaction", "maintenance", "storage", "storage reclaim support", ["db size growing", "quota exceeded"], ["auto compaction", "defrag", "backend size"], ["etcdctl compact", "etcdctl defrag", "etcdctl endpoint status"], ["dbSize", "dbSizeInUse"], ""),
            ("latency_performance", "etcd Latency and Performance", "performance", "latency", "etcd performance triage", ["slow apply", "high fsync latency"], ["disk latency", "network RTT", "request size"], ["etcdctl check perf", "iostat", "prometheus metrics"], ["wal fsync duration", "apply duration"], "dashboard"),
            ("tls_auth", "TLS and Client Authentication", "security", "tls", "certificate authentication support", ["certificate expired", "bad certificate"], ["CA cert", "client cert", "SAN"], ["openssl x509", "etcdctl --cert", "journalctl"], ["certificate expiry", "SAN match"], ""),
            ("watchers_events", "Watchers and Event Backlog", "operations", "watch", "watch and event stream support", ["watch stream blocked", "too old resource version"], ["compaction revision", "watch count", "client lag"], ["etcdctl watch", "metrics query", "endpoint status"], ["watch count", "compacted revision"], ""),
        ],
    },
    {
        "product": "Prometheus",
        "prefix": "prometheus",
        "source": "https://prometheus.io/docs/",
        "topics": [
            ("scrape_targets", "Scrape Targets and Service Discovery", "observability", "scrape", "target discovery support", ["target down", "no metrics"], ["scrape config", "service discovery", "labels"], ["promtool check config", "curl /targets", "kubectl get endpoints"], ["up metric", "scrape duration"], "dashboard"),
            ("alert_rules", "Alert Rules and Alertmanager", "observability", "alerts", "alerting support", ["alert not firing", "alert storm"], ["rule expression", "for duration", "labels"], ["promtool check rules", "curl /rules", "amtool alert"], ["alert state", "pending duration"], "dashboard"),
            ("promql_debug", "PromQL Query Debugging", "observability", "promql", "PromQL support", ["empty query result", "wrong aggregation"], ["label matcher", "range vector", "aggregation"], ["promtool query", "curl /api/v1/query", "curl /api/v1/series"], ["series count", "query duration"], ""),
            ("tsdb_storage", "TSDB Storage and Retention", "storage", "tsdb", "storage retention support", ["disk full", "retention too short"], ["retention time", "block size", "WAL"], ["promtool tsdb analyze", "du -sh", "curl /status/tsdb"], ["head series", "block count"], ""),
            ("remote_write", "Remote Write Pipeline", "operations", "remote_write", "remote write troubleshooting", ["remote write backlog", "samples dropped"], ["queue config", "endpoint status", "retry rate"], ["curl /metrics", "promtool", "remote endpoint logs"], ["pending samples", "dropped samples"], ""),
            ("recording_rules", "Recording Rules and Dashboards", "observability", "rules", "recording rule support", ["dashboard slow", "rule evaluation failed"], ["rule group", "evaluation interval", "recorded series"], ["curl /rules", "promtool check rules", "query recorded metric"], ["evaluation duration", "series cardinality"], ""),
        ],
    },
    {
        "product": "Grafana",
        "prefix": "grafana",
        "source": "https://grafana.com/docs/grafana/latest/",
        "topics": [
            ("datasource_prometheus", "Prometheus Datasource Configuration", "observability", "datasource", "dashboard datasource support", ["datasource query failed", "401 unauthorized"], ["URL", "access mode", "basic auth"], ["grafana datasource test", "curl prometheus", "server logs"], ["datasource status", "HTTP code"], ""),
            ("dashboard_variables", "Dashboard Variables and Templating", "observability", "dashboard", "dashboard variable support", ["empty dashboard panel", "wrong namespace"], ["variable query", "label values", "refresh mode"], ["inspect query", "query label_values", "dashboard JSON"], ["variable value", "panel query"], ""),
            ("alerting_contact", "Grafana Alerting Contact Points", "observability", "alerting", "alert delivery support", ["notification not sent", "duplicate alert"], ["contact point", "notification policy", "silence"], ["alert rule test", "notification history", "server logs"], ["delivery status", "alert state"], "dashboard"),
            ("panel_query", "Panel Query and Time Range", "observability", "panel", "panel troubleshooting", ["panel no data", "query timeout"], ["time range", "datasource", "query step"], ["inspect query", "Explore", "server logs"], ["query time", "data points"], ""),
            ("dashboard_provisioning", "Dashboard Provisioning", "deployment", "provisioning", "dashboard provisioning support", ["dashboard not loaded", "folder mismatch"], ["provisioning path", "provider name", "folder"], ["check provisioning YAML", "restart grafana", "server logs"], ["provider status", "dashboard UID"], ""),
            ("auth_rbac", "Grafana Auth and Folder Permissions", "security", "rbac", "dashboard access support", ["user cannot view dashboard", "permission denied"], ["team role", "folder permission", "org role"], ["check user role", "folder settings", "audit log"], ["permission level", "org id"], ""),
        ],
    },
    {
        "product": "vLLM",
        "prefix": "vllm",
        "source": "https://docs.vllm.ai/",
        "topics": [
            ("openai_server", "OpenAI Compatible Serving", "serving", "api_server", "LLM serving API support", ["API timeout", "model not loaded"], ["model path", "served model name", "host port"], ["vllm serve", "curl /v1/models", "curl /v1/chat/completions"], ["request latency", "loaded model"], "architecture"),
            ("gpu_memory", "GPU Memory and OOM", "performance", "gpu", "GPU memory troubleshooting", ["CUDA out of memory", "worker died"], ["gpu memory utilization", "max model len", "tensor parallel"], ["nvidia-smi", "vllm logs", "CUDA_VISIBLE_DEVICES"], ["VRAM used", "KV cache"], "dashboard"),
            ("kv_cache", "KV Cache Capacity and Context Length", "performance", "kv_cache", "long-context serving support", ["max context error", "low throughput"], ["max_model_len", "block size", "swap space"], ["vllm logs", "benchmark serving", "nvidia-smi"], ["token throughput", "cache blocks"], ""),
            ("quantization", "Quantization and Model Loading", "serving", "model", "model format support", ["unsupported quantization", "load failure"], ["model format", "dtype", "quantization type"], ["vllm serve --dtype", "check model config", "huggingface files"], ["dtype", "model size"], ""),
            ("lora_serving", "LoRA Adapter Serving", "serving", "lora", "adapter serving support", ["adapter not found", "wrong adapter output"], ["adapter path", "base model", "served adapter name"], ["vllm serve --enable-lora", "curl model", "server logs"], ["adapter loaded", "request model"], ""),
            ("k8s_helm", "vLLM on Kubernetes and Helm", "deployment", "kubernetes", "Kubernetes deployment support", ["pod OOM", "GPU not visible"], ["resources.limits", "node selector", "runtime class"], ["kubectl describe pod", "helm get values", "nvidia-smi"], ["GPU allocatable", "pod phase"], "pod_status"),
            ("metrics", "vLLM Metrics and Observability", "observability", "metrics", "LLM serving observability", ["latency spike", "low tokens per second"], ["Prometheus metrics", "request queue", "GPU utilization"], ["curl /metrics", "Grafana dashboard", "server logs"], ["time to first token", "tokens per second"], "dashboard"),
        ],
    },
    {
        "product": "NVIDIA GPU Operator",
        "prefix": "gpu_operator",
        "source": "https://docs.nvidia.com/datacenter/cloud-native/gpu-operator/",
        "topics": [
            ("driver_daemonset", "Driver DaemonSet Readiness", "deployment", "driver", "GPU driver deployment support", ["driver pod not ready", "kernel module missing"], ["driver DaemonSet", "node kernel", "container toolkit"], ["kubectl get pods -n gpu-operator", "kubectl logs driver", "nvidia-smi"], ["driver version", "pod ready"], "pod_status"),
            ("device_plugin", "Device Plugin and GPU Allocation", "operations", "device_plugin", "GPU allocation support", ["GPU not allocatable", "pod pending"], ["device plugin", "allocatable GPU", "resource name"], ["kubectl describe node", "kubectl get daemonset", "kubectl describe pod"], ["nvidia.com/gpu", "allocatable count"], "dashboard"),
            ("mig_strategy", "MIG Strategy and Partitioning", "operations", "mig", "MIG support", ["MIG profile missing", "wrong GPU slice"], ["MIG strategy", "profile name", "node label"], ["nvidia-smi mig", "kubectl get node labels", "gpu-feature-discovery"], ["MIG profile", "GPU slice"], ""),
            ("dcgm_exporter", "DCGM Exporter Metrics", "observability", "dcgm", "GPU metrics support", ["no GPU metrics", "exporter target down"], ["dcgm-exporter", "Prometheus scrape", "GPU UUID"], ["kubectl logs dcgm-exporter", "curl /metrics", "prometheus targets"], ["GPU utilization", "memory used"], "dashboard"),
            ("toolkit_runtime", "Container Toolkit Runtime", "deployment", "runtime", "container runtime support", ["container cannot see GPU", "runtime class missing"], ["nvidia-container-toolkit", "runtime class", "containerd config"], ["crictl info", "kubectl describe pod", "nvidia-smi"], ["runtime handler", "visible devices"], ""),
        ],
    },
    {
        "product": "Apache Kafka",
        "prefix": "kafka",
        "source": "https://kafka.apache.org/documentation/",
        "topics": [
            ("broker_cluster", "Broker Cluster and Controller", "operations", "broker", "Kafka broker support", ["broker unavailable", "controller election"], ["broker id", "controller", "cluster id"], ["kafka-broker-api-versions", "kafka-metadata-quorum", "broker logs"], ["active controller", "broker count"], "architecture"),
            ("topic_partitions", "Topic Partitions and Replication", "operations", "topic", "topic placement support", ["under replicated partitions", "leader imbalance"], ["replication factor", "ISR", "leader"], ["kafka-topics --describe", "kafka-reassign-partitions", "broker logs"], ["under replicated partitions", "ISR count"], ""),
            ("consumer_lag", "Consumer Lag Troubleshooting", "performance", "consumer", "consumer group support", ["consumer lag high", "rebalance loop"], ["consumer group", "offset", "partition assignment"], ["kafka-consumer-groups --describe", "consumer logs", "broker metrics"], ["lag", "current offset"], "dashboard"),
            ("security_sasl_tls", "SASL TLS Authentication", "security", "auth", "Kafka auth support", ["authentication failed", "SSL handshake failed"], ["SASL mechanism", "truststore", "principal"], ["openssl s_client", "kcat", "broker logs"], ["auth error", "certificate expiry"], ""),
            ("retention_storage", "Retention and Log Storage", "storage", "log", "topic retention support", ["disk full", "messages expired too early"], ["retention.ms", "retention.bytes", "log segment"], ["kafka-configs --describe", "du -sh", "broker logs"], ["log size", "segment count"], ""),
        ],
    },
    {
        "product": "Apache Pulsar",
        "prefix": "pulsar",
        "source": "https://pulsar.apache.org/docs/",
        "topics": [
            ("broker_bookkeeper", "Broker and BookKeeper Health", "operations", "broker", "Pulsar cluster support", ["broker unavailable", "bookie down"], ["broker service", "bookie ensemble", "metadata store"], ["pulsar-admin brokers list", "bookkeeper shell listbookies", "broker logs"], ["bookie count", "broker status"], "architecture"),
            ("namespace_topic", "Namespace and Topic Policies", "operations", "namespace", "topic policy support", ["policy not applied", "topic backlog"], ["namespace policy", "retention", "subscription"], ["pulsar-admin namespaces policies", "pulsar-admin topics stats", "broker logs"], ["backlog size", "retention policy"], ""),
            ("subscription_backlog", "Subscription Backlog and Consumer Lag", "performance", "subscription", "consumer backlog support", ["backlog increasing", "consumer slow"], ["subscription", "cursor", "consumer rate"], ["pulsar-admin topics stats", "consumer logs", "broker metrics"], ["backlog", "msgRateOut"], "dashboard"),
            ("auth_tls", "Pulsar Auth and TLS", "security", "auth", "authentication support", ["auth failed", "TLS error"], ["token", "TLS cert", "role permissions"], ["pulsar-client consume", "broker logs", "admin roles"], ["auth result", "certificate status"], ""),
            ("tiered_storage", "Tiered Storage and Offload", "storage", "tiered_storage", "offload support", ["offload failed", "object storage denied"], ["bucket", "credentials", "offload policy"], ["pulsar-admin topics offload", "broker logs", "object store logs"], ["offload status", "object count"], ""),
        ],
    },
]


def main() -> None:
    args = parse_args()
    docs = build_doc_specs()
    output_dir = Path(args.output_dir)
    result = build_dataset(
        docs=docs,
        output_dir=output_dir,
        base_milvus_manifest=Path(args.base_milvus_manifest),
        base_milvus_cases=Path(args.base_milvus_cases),
        base_milvus_visual_cases=Path(args.base_milvus_visual_cases),
        extra_cases_path=Path(args.extra_cases_output),
        full_cases_path=Path(args.full_cases_output),
        visual_extra_cases_path=Path(args.visual_extra_cases_output),
        visual_full_cases_path=Path(args.visual_full_cases_output),
        dataset_card_path=Path(args.dataset_card),
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build AI infrastructure support POC data for DocuMind-MM.")
    parser.add_argument("--output-dir", default="data/ai_infra_poc")
    parser.add_argument("--base-milvus-manifest", default="data/milvus_poc/manifest.json")
    parser.add_argument("--base-milvus-cases", default="eval_cases.milvus.jsonl")
    parser.add_argument("--base-milvus-visual-cases", default="eval_cases.milvus.visual_167.jsonl")
    parser.add_argument("--extra-cases-output", default="eval_cases.ai_infra_extra.jsonl")
    parser.add_argument("--full-cases-output", default="eval_cases.ai_infra_full.jsonl")
    parser.add_argument("--visual-extra-cases-output", default="eval_cases.ai_infra.visual_extra.jsonl")
    parser.add_argument("--visual-full-cases-output", default="eval_cases.ai_infra.visual_full.jsonl")
    parser.add_argument("--dataset-card", default="AI_INFRA_DATASET_CARD.md")
    return parser.parse_args()


def build_doc_specs() -> list[dict]:
    docs: list[dict] = []
    for product_spec in PRODUCT_SPECS:
        for topic in product_spec["topics"]:
            (
                slug,
                title,
                document_type,
                component,
                scope,
                symptoms,
                checks,
                commands,
                metrics,
                visual_kind,
            ) = topic
            doc_id = f"{product_spec['prefix']}_{slug}"
            docs.append({
                "doc_id": doc_id,
                "title": f"{product_spec['product']} {title}",
                "product": product_spec["product"],
                "source_url": product_spec["source"],
                "scope": scope,
                "symptoms": symptoms,
                "checks": checks,
                "commands": commands,
                "metrics": metrics,
                "visual_kind": visual_kind,
                "metadata": {
                    "product": product_spec["product"],
                    "component": component,
                    "document_type": "visual" if visual_kind else document_type,
                    "product_version": "latest",
                    "source": "official_docs_curated",
                    "permission_group": "ai_infra_support",
                    "effective_status": "active",
                },
                "base_document_type": document_type,
            })
    return docs


def build_dataset(
    docs: list[dict],
    output_dir: Path,
    base_milvus_manifest: Path,
    base_milvus_cases: Path,
    base_milvus_visual_cases: Path,
    extra_cases_path: Path,
    full_cases_path: Path,
    visual_extra_cases_path: Path,
    visual_full_cases_path: Path,
    dataset_card_path: Path,
) -> dict:
    source_dir = output_dir / "source_docs"
    pdf_dir = output_dir / "pdfs"
    source_dir.mkdir(parents=True, exist_ok=True)
    pdf_dir.mkdir(parents=True, exist_ok=True)

    base_manifest = load_json(base_milvus_manifest, default=[])
    manifest = list(base_manifest)
    for doc in docs:
        markdown_path = source_dir / f"{doc['doc_id']}.md"
        pdf_path = pdf_dir / f"{doc['doc_id']}.pdf"
        markdown_path.write_text(render_markdown(doc), encoding="utf-8")
        render_pdf(doc, pdf_path)
        manifest.append({
            "doc_id": doc["doc_id"],
            "title": doc["title"],
            "source_url": doc["source_url"],
            "markdown_path": str(markdown_path),
            "pdf_path": str(pdf_path),
            "metadata": doc["metadata"],
        })

    manifest_path = output_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    extra_cases = build_cases(docs)
    base_cases = load_jsonl(base_milvus_cases)
    full_cases = base_cases + renumber_cases(extra_cases, prefix="aiinfra", start=1)
    visual_extra_cases = [row for row in extra_cases if row["category"] == "visual"]
    visual_full_cases = load_jsonl(base_milvus_visual_cases) + renumber_cases(
        visual_extra_cases, prefix="aiinfra_visual", start=1
    )

    write_jsonl(extra_cases_path, renumber_cases(extra_cases, prefix="aiinfra_extra", start=1))
    write_jsonl(full_cases_path, full_cases)
    write_jsonl(visual_extra_cases_path, renumber_cases(visual_extra_cases, prefix="aiinfra_visual_extra", start=1))
    write_jsonl(visual_full_cases_path, visual_full_cases)

    write_dataset_card(
        path=dataset_card_path,
        docs=docs,
        base_doc_count=len(base_manifest),
        total_doc_count=len(manifest),
        base_case_count=len(base_cases),
        extra_case_count=len(extra_cases),
        full_case_count=len(full_cases),
        visual_extra_count=len(visual_extra_cases),
        visual_full_count=len(visual_full_cases),
    )

    return {
        "output_dir": str(output_dir),
        "manifest_path": str(manifest_path),
        "base_doc_count": len(base_manifest),
        "extra_doc_count": len(docs),
        "total_doc_count": len(manifest),
        "extra_cases": str(extra_cases_path),
        "extra_case_count": len(extra_cases),
        "full_cases": str(full_cases_path),
        "full_case_count": len(full_cases),
        "visual_extra_cases": str(visual_extra_cases_path),
        "visual_extra_case_count": len(visual_extra_cases),
        "visual_full_cases": str(visual_full_cases_path),
        "visual_full_case_count": len(visual_full_cases),
        "dataset_card": str(dataset_card_path),
    }


def render_markdown(doc: dict) -> str:
    metadata_lines = "\n".join(f"- {key}: {value}" for key, value in doc["metadata"].items())
    symptoms = "\n".join(f"- {item}" for item in doc["symptoms"])
    checks = "\n".join(f"- {item}" for item in doc["checks"])
    commands = "\n".join(f"- `{item}`" for item in doc["commands"])
    metrics = "\n".join(f"- {item}" for item in doc["metrics"])
    visual_lines: list[str] = []
    if doc["visual_kind"]:
        visual_lines = [
            "## Visual Evidence Page",
            "",
            f"The generated PDF contains a second visual evidence page for `{doc['visual_kind']}`.",
            "It is designed for visual page retrieval questions and includes the following visual anchors:",
            "",
            metrics,
            "",
        ]
    lines = [
        f"# {doc['title']}",
        "",
        f"Source: {doc['source_url']}",
        "",
        "Note: This is a curated, rewritten support document for the DocuMind-MM AI infrastructure RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.",
        "",
        "## Metadata",
        "",
        metadata_lines,
        "",
        "## Support Scope",
        "",
        f"This document supports `{doc['scope']}` in an AI infrastructure private-deployment environment. It is intended for technical support, delivery engineers, and SRE teams who need evidence-grounded answers from deployment, operations, security, observability, and troubleshooting material.",
        "",
        "## Typical Symptoms",
        "",
        symptoms,
        "",
        "## Triage Checklist",
        "",
        checks,
        "",
        "## Commands and Evidence",
        "",
        commands,
        "",
        "## Metrics and Signals",
        "",
        metrics,
        "",
        "## Escalation Notes",
        "",
        "If the first triage pass does not identify the cause, preserve the command output, recent configuration changes, component logs, versions, namespace or cluster name, and exact error message. For private deployment support, never recommend destructive cleanup before verifying backup status and production-data risk.",
        "",
        "## Retrieval Anchors",
        "",
        f"High-value retrieval anchors include `{doc['product']}`, `{doc['metadata']['component']}`, `{doc['base_document_type']}`, `{doc['checks'][0]}`, and `{doc['commands'][0]}`.",
        "",
        *visual_lines,
    ]
    return "\n".join(lines).strip() + "\n"


def render_pdf(doc: dict, path: Path) -> None:
    styles = getSampleStyleSheet()
    story = [
        Paragraph(doc["title"], styles["Title"]),
        Spacer(1, 10),
        Paragraph(f"Source: {doc['source_url']}", styles["Normal"]),
        Spacer(1, 12),
        Paragraph("Support Scope", styles["Heading2"]),
        Paragraph(doc["scope"], styles["BodyText"]),
        Paragraph("Typical Symptoms", styles["Heading2"]),
        Preformatted("\n".join(f"- {item}" for item in doc["symptoms"]), styles["Code"]),
        Paragraph("Triage Checklist", styles["Heading2"]),
        Preformatted("\n".join(f"- {item}" for item in doc["checks"]), styles["Code"]),
        Paragraph("Commands and Evidence", styles["Heading2"]),
        Preformatted("\n".join(f"- {item}" for item in doc["commands"]), styles["Code"]),
        Paragraph("Metrics and Signals", styles["Heading2"]),
        Preformatted("\n".join(f"- {item}" for item in doc["metrics"]), styles["Code"]),
        Paragraph("Escalation Notes", styles["Heading2"]),
        Paragraph(
            "Preserve command output, logs, versions, recent changes, namespace or cluster name, and exact error message. Verify backup and production-data risk before destructive cleanup.",
            styles["BodyText"],
        ),
    ]
    if doc["visual_kind"]:
        story.extend([PageBreak(), VisualEvidencePage(doc)])
    SimpleDocTemplate(str(path), pagesize=A4).build(story)


class VisualEvidencePage(Flowable):
    def __init__(self, doc: dict):
        super().__init__()
        self.doc = doc
        self.width = 500
        self.height = 680

    def wrap(self, avail_width, avail_height):
        self.width = min(avail_width, 500)
        self.height = min(avail_height, 680)
        return self.width, self.height

    def draw(self):
        canvas = self.canv
        canvas.saveState()
        canvas.setFont("Helvetica-Bold", 17)
        canvas.setFillColor(colors.HexColor("#111827"))
        canvas.drawString(0, self.height - 24, self.doc["title"])
        canvas.setFont("Helvetica", 9)
        canvas.setFillColor(colors.HexColor("#4b5563"))
        canvas.drawString(0, self.height - 42, f"Visual runbook: {self.doc['visual_kind']}")
        canvas.line(0, self.height - 54, self.width, self.height - 54)

        kind = self.doc["visual_kind"]
        if kind in {"dashboard"}:
            self._draw_dashboard(canvas)
        elif kind in {"pod_status"}:
            self._draw_status_table(canvas)
        elif kind in {"flowchart"}:
            self._draw_flow(canvas)
        elif kind in {"ports_table"}:
            self._draw_ports(canvas)
        else:
            self._draw_architecture(canvas)
        canvas.restoreState()

    def _draw_box(self, canvas, x, y, w, h, label, fill="#e5f0ff"):
        canvas.setFillColor(colors.HexColor(fill))
        canvas.setStrokeColor(colors.HexColor("#2563eb"))
        canvas.roundRect(x, y, w, h, 6, fill=1, stroke=1)
        canvas.setFillColor(colors.HexColor("#111827"))
        canvas.setFont("Helvetica-Bold", 8)
        canvas.drawCentredString(x + w / 2, y + h / 2 - 3, label[:34])

    def _draw_architecture(self, canvas):
        y = self.height - 120
        labels = [self.doc["product"], self.doc["metadata"]["component"], self.doc["checks"][0], self.doc["commands"][0]]
        for i, label in enumerate(labels):
            self._draw_box(canvas, 30 + i * 110, y - (i % 2) * 90, 96, 48, label)
        canvas.setFont("Helvetica", 9)
        canvas.drawString(36, 210, f"Primary signal: {self.doc['metrics'][0]}")
        canvas.drawString(36, 192, f"Fallback evidence: {self.doc['commands'][-1]}")

    def _draw_dashboard(self, canvas):
        y = self.height - 130
        for i, metric in enumerate(self.doc["metrics"][:4]):
            x = 28 + (i % 2) * 230
            yy = y - (i // 2) * 120
            self._draw_box(canvas, x, yy, 190, 72, metric, fill="#ecfdf5" if i < 2 else "#fef2f2")
            canvas.setFont("Helvetica", 8)
            canvas.drawString(x + 12, yy + 12, "threshold / trend / owner")

    def _draw_status_table(self, canvas):
        headers = ["component", "status", "restarts", "action"]
        rows = [
            [self.doc["metadata"]["component"], "Running", "0", self.doc["checks"][0]],
            ["dependency", "Warning", "2", self.doc["checks"][1]],
            ["support", "Pending", "1", self.doc["commands"][0]],
        ]
        x0, y0 = 24, self.height - 120
        col_w = [120, 90, 70, 190]
        canvas.setFont("Helvetica-Bold", 8)
        for i, h in enumerate(headers):
            canvas.drawString(x0 + sum(col_w[:i]), y0, h)
        canvas.setFont("Helvetica", 8)
        for r, row in enumerate(rows):
            y = y0 - 28 * (r + 1)
            for i, cell in enumerate(row):
                canvas.drawString(x0 + sum(col_w[:i]), y, cell[:28])
        canvas.rect(x0 - 6, y0 - 100, sum(col_w) + 12, 122, stroke=1, fill=0)

    def _draw_flow(self, canvas):
        steps = ["Freeze change", self.doc["checks"][0], self.doc["commands"][0], "Validate", "Rollback / close"]
        y = self.height - 130
        for i, step in enumerate(steps):
            self._draw_box(canvas, 54 + i * 82, y - i * 34, 74, 42, step, fill="#fff7ed")
            if i < len(steps) - 1:
                canvas.line(128 + i * 82, y - i * 34 + 20, 136 + i * 82, y - (i + 1) * 34 + 20)

    def _draw_ports(self, canvas):
        rows = [
            [self.doc["product"], "service", self.doc["commands"][0]],
            [self.doc["metadata"]["component"], "health", self.doc["metrics"][0]],
            ["dependency", "fallback", self.doc["checks"][0]],
        ]
        x0, y0 = 36, self.height - 125
        canvas.setFont("Helvetica-Bold", 9)
        canvas.drawString(x0, y0, "Component")
        canvas.drawString(x0 + 150, y0, "Purpose")
        canvas.drawString(x0 + 280, y0, "Evidence")
        canvas.setFont("Helvetica", 8)
        for idx, row in enumerate(rows):
            y = y0 - 30 * (idx + 1)
            canvas.drawString(x0, y, row[0][:24])
            canvas.drawString(x0 + 150, y, row[1])
            canvas.drawString(x0 + 280, y, row[2][:28])
        canvas.rect(x0 - 8, y0 - 112, 440, 132, stroke=1, fill=0)


def build_cases(docs: list[dict]) -> list[dict]:
    rows: list[dict] = []
    for doc in docs:
        rows.extend(doc_text_cases(doc))
        if doc["visual_kind"]:
            rows.extend(doc_visual_cases(doc))
    return renumber_cases(rows, prefix="aiinfra_extra", start=1)


def doc_text_cases(doc: dict) -> list[dict]:
    product = doc["product"]
    component = doc["metadata"]["component"]
    doc_type = doc["base_document_type"]
    page = [1]
    common = {
        "doc_id": doc["doc_id"],
        "expected_doc_type": doc["metadata"]["document_type"],
        "product": product,
        "product_version": "latest",
        "permission_group": "ai_infra_support",
    }
    return [
        {
            **common,
            "question": f"{product} 的 {component} 支持文档主要用于排查什么场景？",
            "category": doc_type,
            "expected_any": [doc["scope"], component, product],
            "expected_all": [product],
            "expected_pages": page,
        },
        {
            **common,
            "question": f"遇到 {doc['symptoms'][0]} 时，应该先收集哪些证据？",
            "category": doc_type,
            "expected_any": doc["checks"][:3],
            "expected_all": [component],
            "expected_pages": page,
        },
        {
            **common,
            "question": f"排查 {component} 问题时可以使用哪些命令？",
            "category": doc_type,
            "expected_any": doc["commands"][:3],
            "expected_all": [product],
            "expected_pages": page,
        },
        {
            **common,
            "question": f"{doc['symptoms'][-1]} 这种现象通常要关注哪些指标？",
            "category": doc_type,
            "expected_any": doc["metrics"][:2],
            "expected_all": [component],
            "expected_pages": page,
        },
        {
            **common,
            "question": f"为什么 {doc['checks'][0]} 可以作为 {product} 运维问答的检索锚点？",
            "category": doc_type,
            "expected_any": [doc["checks"][0], doc["commands"][0], component],
            "expected_all": [product],
            "expected_pages": page,
        },
        {
            **common,
            "question": f"{product} 私有化交付排障时，为什么不能在确认备份前做破坏性清理？",
            "category": doc_type,
            "expected_any": ["backup", "production-data risk", "destructive cleanup"],
            "expected_all": ["support"],
            "expected_pages": page,
        },
    ]


def doc_visual_cases(doc: dict) -> list[dict]:
    common = {
        "doc_id": doc["doc_id"],
        "category": "visual",
        "expected_doc_type": "visual",
        "product": doc["product"],
        "product_version": "latest",
        "permission_group": "ai_infra_support",
        "expected_pages": [2],
    }
    return [
        {
            **common,
            "question": f"{doc['title']} 的视觉证据页中优先看哪些状态或指标？",
            "expected_any": doc["metrics"][:3],
            "expected_all": [doc["metadata"]["component"]],
        },
        {
            **common,
            "question": f"视觉页里哪个命令可用于定位 {doc['metadata']['component']} 问题？",
            "expected_any": doc["commands"][:2],
            "expected_all": [doc["product"]],
        },
        {
            **common,
            "question": f"如果只看视觉 runbook，{doc['symptoms'][0]} 应该先检查哪个证据？",
            "expected_any": doc["checks"][:2],
            "expected_all": [doc["metadata"]["component"]],
        },
        {
            **common,
            "question": f"视觉页中 {doc['product']} 的 {doc['metadata']['component']} 风险由哪些信号判断？",
            "expected_any": doc["metrics"] + doc["checks"][:1],
            "expected_all": [doc["product"]],
        },
    ]


def renumber_cases(rows: list[dict], prefix: str, start: int = 1) -> list[dict]:
    numbered = []
    for idx, row in enumerate(rows, start=start):
        new_row = dict(row)
        new_row["case_id"] = f"{prefix}_{idx:04d}"
        numbered.append(new_row)
    return numbered


def load_json(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n", encoding="utf-8")


def write_dataset_card(
    path: Path,
    docs: list[dict],
    base_doc_count: int,
    total_doc_count: int,
    base_case_count: int,
    extra_case_count: int,
    full_case_count: int,
    visual_extra_count: int,
    visual_full_count: int,
) -> None:
    by_product: dict[str, int] = {}
    by_type: dict[str, int] = {}
    for doc in docs:
        by_product[doc["product"]] = by_product.get(doc["product"], 0) + 1
        doc_type = doc["metadata"]["document_type"]
        by_type[doc_type] = by_type.get(doc_type, 0) + 1

    product_lines = "\n".join(f"- {key}: {value}" for key, value in sorted(by_product.items()))
    type_lines = "\n".join(f"- {key}: {value}" for key, value in sorted(by_type.items()))
    lines = [
        "# AI Infrastructure Support RAG POC Dataset",
        "",
        "This dataset extends the original Milvus support POC into an AI infrastructure private-deployment and operations support scenario.",
        "",
        "## Scale",
        "",
        f"- Base Milvus documents: {base_doc_count}",
        f"- Added AI infrastructure documents: {len(docs)}",
        f"- Total manifest documents: {total_doc_count}",
        f"- Base Milvus eval cases: {base_case_count}",
        f"- Added eval cases: {extra_case_count}",
        f"- Combined eval cases: {full_case_count}",
        f"- Added visual eval cases: {visual_extra_count}",
        f"- Combined visual eval cases: {visual_full_count}",
        "",
        "## Added Products",
        "",
        product_lines,
        "",
        "## Added Document Types",
        "",
        type_lines,
        "",
        "## Business Scenario",
        "",
        "The expanded dataset models AI infrastructure private delivery and technical support. It covers vector database support, Kubernetes operations, Helm release management, Docker runtime checks, MinIO object storage, etcd disaster recovery, Prometheus/Grafana observability, vLLM serving, GPU Operator troubleshooting, and Kafka/Pulsar messaging support.",
        "",
        "## Generated Files",
        "",
        "- `data/ai_infra_poc/manifest.json`",
        "- `data/ai_infra_poc/source_docs/`",
        "- `data/ai_infra_poc/pdfs/`",
        "- `eval_cases.ai_infra_extra.jsonl`",
        "- `eval_cases.ai_infra_full.jsonl`",
        "- `eval_cases.ai_infra.visual_extra.jsonl`",
        "- `eval_cases.ai_infra.visual_full.jsonl`",
        "",
        "## Data Policy",
        "",
        "The documents are curated and rewritten support notes derived from public official documentation. They are intended for reproducible RAG evaluation and do not contain private company data.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
