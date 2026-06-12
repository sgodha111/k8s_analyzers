from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import gzip
import io
import mimetypes
import re
import zipfile


MAX_TEXT_CHARS = 250_000
MAX_ZIP_MEMBERS = 10
MAX_ZIP_MEMBER_BYTES = 2 * 1024 * 1024

SEVERITY_RANK = {
    'info': 0,
    'low': 1,
    'medium': 2,
    'high': 3,
    'critical': 4,
}


@dataclass(frozen=True)
class Rule:
    rule_id: str
    title: str
    category: str
    severity: str
    patterns: tuple[str, ...]
    explanation: str
    next_steps: tuple[str, ...]
    commands: tuple[str, ...]


RULES = (
    Rule(
        'crash_loop',
        'Container is repeatedly restarting',
        'Pods and containers',
        'critical',
        (r'\bCrashLoopBackOff\b', r'Back-off restarting failed container', r'backoff.*restart'),
        'A container is starting, failing, and being restarted by Kubernetes.',
        (
            'Check the previous container logs and recent deployment changes.',
            'Verify required environment variables, config files, and application startup dependencies.',
        ),
        (
            'kubectl describe pod <pod> -n <namespace>',
            'kubectl logs <pod> -n <namespace> --previous',
        ),
    ),
    Rule(
        'image_pull',
        'Container image cannot be pulled',
        'Images and registry',
        'high',
        (
            r'\bImagePullBackOff\b',
            r'\bErrImagePull\b',
            r'pull access denied',
            r'manifest (unknown|not found)',
            r'no basic auth credentials',
            r'failed to pull image',
        ),
        'Kubernetes cannot download the requested container image from the registry.',
        (
            'Check the image name, tag, registry path, and imagePullSecrets.',
            'Confirm the node can reach the container registry.',
        ),
        (
            'kubectl describe pod <pod> -n <namespace>',
            'kubectl get secret -n <namespace>',
        ),
    ),
    Rule(
        'oom_killed',
        'Container was killed because of memory pressure',
        'Resources',
        'critical',
        (r'\bOOMKilled\b', r'exit code 137', r'out of memory', r'Cannot allocate memory'),
        'The container likely exceeded its memory limit or the node was under memory pressure.',
        (
            'Compare memory requests and limits with actual usage.',
            'Increase the limit or reduce the application memory footprint.',
        ),
        (
            'kubectl top pod <pod> -n <namespace>',
            'kubectl describe pod <pod> -n <namespace>',
        ),
    ),
    Rule(
        'scheduling',
        'Pod cannot be scheduled onto a node',
        'Scheduling',
        'high',
        (
            r'\bFailedScheduling\b',
            r'Insufficient (cpu|memory|ephemeral-storage)',
            r"didn'?t match Pod'?s node affinity",
            r'untolerated taint',
            r'0/\d+ nodes are available',
        ),
        'The scheduler did not find a node that satisfies resource, affinity, or taint constraints.',
        (
            'Review requested CPU and memory against available node capacity.',
            'Check node selectors, affinity rules, tolerations, and taints.',
        ),
        (
            'kubectl describe pod <pod> -n <namespace>',
            'kubectl get nodes',
        ),
    ),
    Rule(
        'probes',
        'Health probe is failing',
        'Health checks',
        'high',
        (r'Liveness probe failed', r'Readiness probe failed', r'Startup probe failed', r'probe failed'),
        'Kubernetes health checks are not receiving the expected response from the container.',
        (
            'Verify the probe path, port, timeout, and initialDelaySeconds.',
            'Check whether the application is slower to start than the configured probe allows.',
        ),
        (
            'kubectl describe pod <pod> -n <namespace>',
            'kubectl logs <pod> -n <namespace>',
        ),
    ),
    Rule(
        'container_config',
        'Container configuration is invalid or missing',
        'Configuration',
        'high',
        (
            r'\bCreateContainerConfigError\b',
            r'\bCreateContainerError\b',
            r'configmap .* not found',
            r'secret .* not found',
            r'couldn.t find key .* in (Secret|ConfigMap)',
        ),
        'The pod references configuration that Kubernetes cannot resolve or apply.',
        (
            'Confirm referenced ConfigMaps, Secrets, keys, volume mounts, and envFrom entries exist.',
            'Check that the workload is deployed into the expected namespace.',
        ),
        (
            'kubectl get configmap,secret -n <namespace>',
            'kubectl describe pod <pod> -n <namespace>',
        ),
    ),
    Rule(
        'rbac',
        'Permission or RBAC problem detected',
        'Access control',
        'high',
        (
            r'\bforbidden\b',
            r'\bUnauthorized\b',
            r'\bRBAC\b',
            r'cannot (list|get|watch|create|update|patch|delete) resource',
            r'serviceaccount .* not found',
        ),
        'A service account, user, or controller does not have permission for the requested Kubernetes action.',
        (
            'Check Role, ClusterRole, RoleBinding, and ClusterRoleBinding permissions.',
            'Confirm the workload is using the intended service account.',
        ),
        (
            'kubectl auth can-i <verb> <resource> -n <namespace> --as system:serviceaccount:<namespace>:<serviceaccount>',
            'kubectl get role,rolebinding,clusterrole,clusterrolebinding -A',
        ),
    ),
    Rule(
        'network',
        'Network connectivity problem detected',
        'Networking',
        'medium',
        (
            r'connection refused',
            r'i/o timeout',
            r'context deadline exceeded',
            r'no such host',
            r'Temporary failure in name resolution',
            r'TLS handshake timeout',
        ),
        'The workload appears unable to connect to a dependency, service, DNS name, or API endpoint.',
        (
            'Verify Service selectors, Endpoints, NetworkPolicies, DNS, and upstream availability.',
            'Test the destination from a debug pod in the same namespace.',
        ),
        (
            'kubectl get svc,endpoints -n <namespace>',
            'kubectl run netcheck --rm -it --image=busybox:1.36 -n <namespace> -- sh',
        ),
    ),
    Rule(
        'certificate',
        'TLS certificate problem detected',
        'Security',
        'medium',
        (
            r'\bx509:',
            r'certificate .* expired',
            r'certificate signed by unknown authority',
            r'certificate is not valid',
        ),
        'A client or component rejected a certificate during TLS validation.',
        (
            'Inspect the certificate chain, expiration date, and CA bundle mounted into the pod.',
            'Check cert-manager or secret rotation status if certificates are managed automatically.',
        ),
        (
            'kubectl get secret -n <namespace>',
            'kubectl describe certificate -A',
        ),
    ),
    Rule(
        'storage',
        'Volume or persistent storage problem detected',
        'Storage',
        'high',
        (
            r'MountVolume.*failed',
            r'Unable to attach or mount volumes',
            r'persistentvolumeclaim .* not found',
            r'failed to provision volume',
            r'Multi-Attach error',
            r'volume .* not found',
        ),
        'The pod cannot mount or attach one of its requested volumes.',
        (
            'Check PVC, PV, StorageClass, access mode, and CSI driver events.',
            'Confirm the volume can be attached to the selected node.',
        ),
        (
            'kubectl get pvc,pv,storageclass -A',
            'kubectl describe pvc <pvc> -n <namespace>',
        ),
    ),
    Rule(
        'node_health',
        'Node health problem detected',
        'Node health',
        'high',
        (
            r'\bNodeNotReady\b',
            r'\bKubeletNotReady\b',
            r'node\(s\) had condition',
            r'\bDiskPressure\b',
            r'\bMemoryPressure\b',
            r'\bPIDPressure\b',
        ),
        'A node condition may be blocking scheduling or causing workload instability.',
        (
            'Inspect node conditions, kubelet status, disk usage, and recent node events.',
            'Move affected workloads away from unhealthy nodes if needed.',
        ),
        (
            'kubectl describe node <node>',
            'kubectl get events -A --sort-by=.lastTimestamp',
        ),
    ),
    Rule(
        'dns',
        'Cluster DNS issue suspected',
        'DNS',
        'medium',
        (r'\bCoreDNS\b', r'\bcoredns\b', r'\bSERVFAIL\b', r'\bNXDOMAIN\b', r'lookup .* on .*: no such host'),
        'The file contains DNS failure indicators or CoreDNS references.',
        (
            'Check CoreDNS pods, kube-dns service, and upstream DNS configuration.',
            'Run DNS lookups from a pod in the affected namespace.',
        ),
        (
            'kubectl get pods -n kube-system -l k8s-app=kube-dns',
            'kubectl logs -n kube-system -l k8s-app=kube-dns',
        ),
    ),
    Rule(
        'yaml_manifest',
        'Kubernetes manifest or YAML validation issue',
        'Manifests',
        'medium',
        (
            r'error converting YAML to JSON',
            r'did not find expected key',
            r'\bunknown field\b',
            r'\binvalid apiVersion\b',
            r'no matches for kind',
        ),
        'The Kubernetes manifest may be malformed, incompatible with the cluster, or using an invalid API.',
        (
            'Validate the manifest against the target cluster version.',
            'Check indentation, apiVersion, kind, and field names.',
        ),
        (
            'kubectl apply --dry-run=server -f <file>',
            'kubectl explain <kind> --recursive',
        ),
    ),
    Rule(
        'admission',
        'Admission controller or quota denied the request',
        'Policy',
        'medium',
        (
            r'exceeded quota',
            r'\bLimitRange\b',
            r'admission webhook .* denied',
            r'denied the request',
            r'violates PodSecurity',
        ),
        'A quota, limit range, admission webhook, or policy rejected the workload.',
        (
            'Review namespace ResourceQuota, LimitRange, PodSecurity, and validating webhooks.',
            'Compare the manifest with the policy requirement named in the event.',
        ),
        (
            'kubectl get resourcequota,limitrange -n <namespace>',
            'kubectl get validatingwebhookconfiguration,mutatingwebhookconfiguration',
        ),
    ),
    Rule(
        'generic_error',
        'Application or component error messages found',
        'General errors',
        'medium',
        (r'\b(FATAL|PANIC|ERROR|Exception)\b', r'\bfailed\b', r'\bTraceback\b'),
        'The file contains error-level messages that may require application-specific investigation.',
        (
            'Inspect the evidence lines around the first error and correlate them with deployment time.',
            'Search for the same error across related pods or containers.',
        ),
        (
            'kubectl logs <pod> -n <namespace>',
            'kubectl get events -n <namespace> --sort-by=.lastTimestamp',
        ),
    ),
)


def analyze_uploaded_file(uploaded_file, context_notes=''):
    raw = _read_uploaded_file(uploaded_file)
    extracted = _extract_text(uploaded_file.name, raw)
    text = extracted['text']
    lines = text.splitlines() if text else []
    findings = _detect_findings(lines)
    log_levels = _count_log_levels(text)
    severity_counts = _count_severities(findings)
    overall = _build_overall(findings, bool(text), extracted['notes'])
    commands = _unique_commands(findings)

    return {
        'overall': overall,
        'findings': findings,
        'commands': commands,
        'metadata': _build_metadata(uploaded_file, raw, extracted, lines, context_notes),
        'severity_counts': severity_counts,
        'log_levels': log_levels,
        'notes': extracted['notes'],
        'analysis_method': 'Local Kubernetes AI ruleset',
    }


def _read_uploaded_file(uploaded_file):
    chunks = []
    for chunk in uploaded_file.chunks():
        chunks.append(chunk)
    try:
        uploaded_file.seek(0)
    except (AttributeError, OSError):
        pass
    return b''.join(chunks)


def _extract_text(filename, raw):
    notes = []
    payloads = _payloads_from_file(filename, raw, notes)
    decoded_sections = []

    for label, payload in payloads:
        decoded, source = _decode_payload(payload)
        if decoded:
            decoded_sections.append(f'--- {label} ({source}) ---\n{decoded}')

    text = '\n\n'.join(decoded_sections).strip()
    if len(text) > MAX_TEXT_CHARS:
        text = text[:MAX_TEXT_CHARS]
        notes.append(f'Analysis used the first {_format_size(MAX_TEXT_CHARS)} of extracted text.')

    if not text:
        notes.append('No readable text could be extracted from this file.')

    guessed_type = mimetypes.guess_type(filename)[0] or 'unknown'
    return {
        'text': text,
        'content_type': guessed_type,
        'notes': notes,
    }


def _payloads_from_file(filename, raw, notes):
    lower_name = filename.lower()

    if raw.startswith(b'\x1f\x8b') or lower_name.endswith('.gz'):
        try:
            return [(filename, gzip.decompress(raw))]
        except OSError:
            notes.append('The file looked like gzip data, but it could not be decompressed.')

    if zipfile.is_zipfile(io.BytesIO(raw)):
        payloads = []
        try:
            with zipfile.ZipFile(io.BytesIO(raw)) as archive:
                members = [item for item in archive.infolist() if not item.is_dir()]
                for member in members[:MAX_ZIP_MEMBERS]:
                    with archive.open(member) as file_obj:
                        payloads.append((member.filename, file_obj.read(MAX_ZIP_MEMBER_BYTES)))
                if len(members) > MAX_ZIP_MEMBERS:
                    notes.append(f'Only the first {MAX_ZIP_MEMBERS} files in the zip were analyzed.')
        except zipfile.BadZipFile:
            notes.append('The file looked like zip data, but it could not be opened.')
        if payloads:
            return payloads

    return [(filename, raw)]


def _decode_payload(payload):
    for encoding in ('utf-8-sig', 'utf-16', 'latin-1'):
        try:
            decoded = payload.decode(encoding)
        except UnicodeDecodeError:
            continue
        if _text_quality(decoded) >= 0.78:
            return decoded, encoding

    strings = _extract_printable_strings(payload)
    if strings:
        return strings, 'printable strings'

    return '', 'binary'


def _text_quality(text):
    if not text:
        return 0
    printable = 0
    for char in text:
        if char.isprintable() or char in '\n\r\t':
            printable += 1
    return printable / len(text)


def _extract_printable_strings(payload):
    matches = re.findall(rb'[A-Za-z0-9_/@:.,=+\[\](){}<>#%| \-]{6,}', payload)
    if not matches:
        return ''
    decoded = []
    for match in matches[:5000]:
        decoded.append(match.decode('latin-1', errors='ignore').strip())
    return '\n'.join(item for item in decoded if item)


def _detect_findings(lines):
    if not lines:
        return []

    findings = []
    for rule in RULES:
        evidence = []
        total = 0
        compiled_patterns = [re.compile(pattern, re.IGNORECASE) for pattern in rule.patterns]
        for line_number, line in enumerate(lines, start=1):
            if any(pattern.search(line) for pattern in compiled_patterns):
                total += 1
                if len(evidence) < 6:
                    evidence.append(
                        {
                            'line_number': line_number,
                            'text': _clip_line(line),
                        }
                    )
        if total:
            findings.append(_finding_from_rule(rule, total, evidence))

    findings.sort(key=lambda item: (item['severity_rank'], item['total_occurrences']), reverse=True)
    return findings


def _finding_from_rule(rule, total, evidence):
    confidence = 50 + min(total, 6) * 6 + SEVERITY_RANK[rule.severity] * 5
    return {
        'id': rule.rule_id,
        'title': rule.title,
        'category': rule.category,
        'severity': rule.severity,
        'severity_label': rule.severity.title(),
        'severity_rank': SEVERITY_RANK[rule.severity],
        'confidence': min(confidence, 98),
        'total_occurrences': total,
        'explanation': rule.explanation,
        'next_steps': list(rule.next_steps),
        'commands': list(rule.commands),
        'evidence': evidence,
    }


def _build_overall(findings, has_text, notes):
    if not has_text:
        return {
            'status': 'Needs readable log data',
            'severity': 'info',
            'severity_label': 'Info',
            'confidence': 20,
            'summary': 'The file was accepted, but there was not enough readable text to diagnose a Kubernetes issue.',
        }

    if not findings:
        return {
            'status': 'No clear Kubernetes failure pattern',
            'severity': 'low',
            'severity_label': 'Low',
            'confidence': 45,
            'summary': 'The analyzer did not find a known Kubernetes failure signature in the extracted text.',
        }

    top = findings[0]
    extra = ''
    if notes:
        extra = ' Some extraction limits or notes apply.'

    return {
        'status': top['title'],
        'severity': top['severity'],
        'severity_label': top['severity_label'],
        'confidence': top['confidence'],
        'summary': f'Top finding is {top["category"].lower()} with {top["total_occurrences"]} matching signal(s).{extra}',
    }


def _build_metadata(uploaded_file, raw, extracted, lines, context_notes):
    metadata = [
        {'label': 'File name', 'value': uploaded_file.name},
        {'label': 'File size', 'value': _format_size(len(raw))},
        {'label': 'Detected type', 'value': extracted['content_type']},
        {'label': 'Lines analyzed', 'value': f'{len(lines):,}'},
    ]
    if context_notes.strip():
        metadata.append({'label': 'Context', 'value': context_notes.strip()[:180]})
    return metadata


def _count_severities(findings):
    counts = Counter(finding['severity'] for finding in findings)
    return [
        {
            'label': severity.title(),
            'value': counts.get(severity, 0),
            'severity': severity,
        }
        for severity in ('critical', 'high', 'medium', 'low', 'info')
    ]


def _count_log_levels(text):
    levels = Counter()
    if text:
        for match in re.findall(r'\b(FATAL|PANIC|ERROR|ERR|WARN|WARNING|INFO|DEBUG|TRACE)\b', text, re.IGNORECASE):
            normalized = match.upper()
            if normalized == 'ERR':
                normalized = 'ERROR'
            if normalized == 'WARNING':
                normalized = 'WARN'
            levels[normalized] += 1
    return [
        {'label': level, 'value': levels.get(level, 0)}
        for level in ('FATAL', 'PANIC', 'ERROR', 'WARN', 'INFO', 'DEBUG', 'TRACE')
    ]


def _unique_commands(findings):
    commands = []
    for finding in findings:
        for command in finding['commands']:
            if command not in commands:
                commands.append(command)
    return commands[:8]


def _clip_line(line):
    cleaned = re.sub(r'\s+', ' ', line).strip()
    if len(cleaned) <= 220:
        return cleaned
    return cleaned[:217] + '...'


def _format_size(size):
    value = float(size)
    for unit in ('B', 'KB', 'MB', 'GB'):
        if value < 1024 or unit == 'GB':
            if unit == 'B':
                return f'{int(value)} {unit}'
            return f'{value:.1f} {unit}'
        value /= 1024
