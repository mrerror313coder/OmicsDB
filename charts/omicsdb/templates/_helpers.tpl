{{- define "omicsdb.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "omicsdb.fullname" -}}
{{- printf "%s-%s" .Release.Name (include "omicsdb.name" .) | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "omicsdb.chart" -}}
{{- printf "%s-%s" .Chart.Name .Chart.Version -}}
{{- end -}}
