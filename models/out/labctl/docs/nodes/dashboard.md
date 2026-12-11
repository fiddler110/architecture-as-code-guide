---
architecture: ../../../../labctl.architecture.json
node-id: dashboard
id: "dashboard"
title: "labctl dashboard"
---

# labctl dashboard

## Details
<div class="table-container">
    <table>
        <tbody>
        <tr>
            <th>Unique Id</th>
            <td>dashboard</td>
        </tr>
        <tr>
            <th>Name</th>
            <td>labctl dashboard</td>
        </tr>
        <tr>
            <th>Description</th>
            <td>Read-only UI, update checks, Trivy scans, policy, ntfy pushes</td>
        </tr>
        <tr>
            <th>Node Type</th>
            <td>service</td>
        </tr>
        </tbody>
    </table>
</div>

## Interfaces
<p class="empty-message">No interfaces defined.</p>

## Related Nodes
<p align="center">
  <img src="_diagrams/dashboard-1.svg" alt="Diagram 1" />
</p>

## Controls
### Read Only

Dashboard can never write to Docker

<div class="table-container">
    <table>
        <thead>
        <tr>
            <th>Key</th>
            <th>Value</th>
        </tr>
        </thead>
        <tbody>
        <tr>
            <td><b>Labctl Ro</b></td>
            <td>
                <table class="nested-table">
                        <tbody>
                        <tr>
                            <td><b>Requirement Url</b></td>
                            <td>
                                https://calm.finos.org/release/1.2/meta/control-requirement.json
                                    </td>
                        </tr>
                        <tr>
                            <td><b>Control Id</b></td>
                            <td>
                                labctl-ro
                                    </td>
                        </tr>
                        <tr>
                            <td><b>Name</b></td>
                            <td>
                                Dashboard is read-only
                                    </td>
                        </tr>
                        <tr>
                            <td><b>Description</b></td>
                            <td>
                                All container changes go through the worker and guard
                                    </td>
                        </tr>
                        </tbody>
                    </table>
            </td>
        </tr>
        </tbody>
    </table>
</div>


## Metadata
<p class="empty-message">No metadata defined.</p>
