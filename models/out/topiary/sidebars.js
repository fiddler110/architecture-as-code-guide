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
                'nodes/browser',
                'nodes/public',
                'nodes/lab',
                'nodes/web-lab',
                'nodes/gateway',
                'nodes/allocator',
                'nodes/web-terminal',
                'nodes/git-server',
                'nodes/modules',
                'nodes/presentation',
                'nodes/sandbox',
                'nodes/runner',
                'nodes/cloud',
                'nodes/ctf'
            ],
        },
        {
            type: 'category',
            label: 'Relationships',
            items: [
                'relationships/c-public',
                'relationships/c-lab',
                'relationships/c-web',
                'relationships/c-sand',
                'relationships/b-gw',
                'relationships/gw-al',
                'relationships/gw-wt',
                'relationships/gw-git',
                'relationships/gw-pr',
                'relationships/gw-mod',
                'relationships/al-wt',
                'relationships/wt-git',
                'relationships/mod-run',
                'relationships/mod-cloud'
            ],
        },
    ],
};

