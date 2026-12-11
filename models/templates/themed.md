# Themed views

## Custom colours + highlighted trust-boundary nodes
{{block-architecture this highlight-nodes="guard,egress" theme-colors='{"boundary":{"fill":"#e3f2fd","stroke":"#1976d2"},"node":{"fill":"#fff3e0","stroke":"#f57c00"},"iface":{"fill":"#f3e5f5","stroke":"#7b1fa2"},"highlight":{"fill":"#ffcdd2","stroke":"#c62828","strokeWidth":"3px"}}'}}

## Dark preset
{{block-architecture this theme="dark"}}

## Focused: only the write path
{{block-architecture this focus-nodes="dashboard,worker,guard,docker-engine" highlight-nodes="guard"}}
