module.exports = {
    docs: [
        {
            type: 'doc',
            id: 'index',
            label: 'Home',
        },
        {
            type: 'category',
            label: 'Nodes',
            items: [
                'nodes/operator',
                'nodes/reverse-proxy',
                'nodes/dashboard',
                'nodes/reader',
                'nodes/worker',
                'nodes/guard',
                'nodes/egress',
                'nodes/ntfy',
                'nodes/docker-engine',
                'nodes/internet'
            ],
        },
        {
            type: 'category',
            label: 'Relationships',
            items: [
                'relationships/r-op-proxy',
                'relationships/r-proxy-dash',
                'relationships/r-dash-reader',
                'relationships/r-reader-engine',
                'relationships/r-dash-worker',
                'relationships/r-worker-guard',
                'relationships/r-guard-engine',
                'relationships/r-dash-egress',
                'relationships/r-worker-egress',
                'relationships/r-egress-net',
                'relationships/r-dash-ntfy'
            ],
        },
    ],
};

