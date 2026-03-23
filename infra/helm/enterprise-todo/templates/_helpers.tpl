{{/*
通用 Helm 模板辅助函数

学习要点：
1. define 定义可复用的模板片段
2. include 在其他模板中引用这些片段
3. 减少重复代码，保持 DRY 原则
*/}}

{{/* Chart 全名 */}}
{{- define "enterprise-todo.fullname" -}}
{{- .Release.Name | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/* 通用标签 */}}
{{- define "enterprise-todo.labels" -}}
app.kubernetes.io/managed-by: {{ .Release.Service }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
helm.sh/chart: {{ .Chart.Name }}-{{ .Chart.Version }}
project: {{ .Values.global.labels.project }}
{{- end }}
