---
architecture: ../../../labctl.architecture.json
id: index
title: Welcome to CALM Documentation
sidebar_position: 1
slug: /
---

# Welcome to CALM Documentation

This documentation is generated from the **CALM Architecture-as-Code** model.

## High Level Architecture
<p align="center">
  <img src="_diagrams/index-1.svg" alt="Diagram 1" />
</p>

## Nodes
- [Operator](nodes/operator.md)
- [Reverse proxy](nodes/reverse-proxy.md)
- [labctl dashboard](nodes/dashboard.md)
- [labctl-reader](nodes/reader.md)
- [labctl-worker](nodes/worker.md)
- [labctl-guard](nodes/guard.md)
- [labctl-egress](nodes/egress.md)
- [ntfy](nodes/ntfy.md)
- [Docker engine](nodes/docker-engine.md)
- [Allowlisted internet](nodes/internet.md)

## Relationships
- [R Op Proxy](relationships/r-op-proxy.md)
- [R Proxy Dash](relationships/r-proxy-dash.md)
- [R Dash Reader](relationships/r-dash-reader.md)
- [R Reader Engine](relationships/r-reader-engine.md)
- [R Dash Worker](relationships/r-dash-worker.md)
- [R Worker Guard](relationships/r-worker-guard.md)
- [R Guard Engine](relationships/r-guard-engine.md)
- [R Dash Egress](relationships/r-dash-egress.md)
- [R Worker Egress](relationships/r-worker-egress.md)
- [R Egress Net](relationships/r-egress-net.md)
- [R Dash Ntfy](relationships/r-dash-ntfy.md)

## Flows
_No flows defined._

## Metadata
<p class="empty-message">No metadata defined.</p>

## ADRs
_No ADRs defined._
