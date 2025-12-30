'use client';

import React, { useCallback, useState, useMemo } from 'react';
import ReactFlow, {
    Node,
    Edge,
    Controls,
    Background,
    MiniMap,
    Connection,
    addEdge,
    useNodesState,
    useEdgesState,
    ReactFlowProvider,
    Panel,
    BackgroundVariant,
} from 'reactflow';
import 'reactflow/dist/style.css';

import { SendMessageNode } from './nodes/SendMessageNode';
import { CollectInputNode } from './nodes/CollectInputNode';
import { ConditionNode } from './nodes/ConditionNode';
import { ApiTriggerNode } from './nodes/ApiTriggerNode';
import { NodePalette } from './NodePalette';

// ═══════════════════════════════════════════════════════════════════════════════
// TYPES
// ═══════════════════════════════════════════════════════════════════════════════

export interface FlowData {
    flowId: string;
    name: string;
    nodes: Node[];
    edges: Edge[];
    variables: Record<string, { type: string; default: any }>;
}

interface FlowCanvasProps {
    initialData?: FlowData;
    onSave?: (data: FlowData) => void;
    flowId?: string;
    flowName?: string;
}

// ═══════════════════════════════════════════════════════════════════════════════
// CUSTOM NODE TYPES REGISTRATION
// ═══════════════════════════════════════════════════════════════════════════════

const nodeTypes = {
    sendMessage: SendMessageNode,
    collectInput: CollectInputNode,
    condition: ConditionNode,
    apiTrigger: ApiTriggerNode,
};

// Default node dimensions and styling
const defaultNodeStyle = {
    width: 280,
    padding: 16,
};

// ═══════════════════════════════════════════════════════════════════════════════
// INITIAL NODES (Start node)
// ═══════════════════════════════════════════════════════════════════════════════

const initialNodes: Node[] = [
    {
        id: 'start',
        type: 'input',
        position: { x: 250, y: 50 },
        data: { label: '🚀 Flow Start' },
        style: {
            background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            color: 'white',
            border: 'none',
            borderRadius: '12px',
            padding: '12px 24px',
            fontWeight: 600,
        },
    },
];

const initialEdges: Edge[] = [];

// ═══════════════════════════════════════════════════════════════════════════════
// FLOW CANVAS COMPONENT
// ═══════════════════════════════════════════════════════════════════════════════

function FlowCanvasInner({ initialData, onSave, flowId, flowName }: FlowCanvasProps) {
    const [nodes, setNodes, onNodesChange] = useNodesState(
        initialData?.nodes || initialNodes
    );
    const [edges, setEdges, onEdgesChange] = useEdgesState(
        initialData?.edges || initialEdges
    );
    const [selectedNode, setSelectedNode] = useState<Node | null>(null);
    const [flowVariables, setFlowVariables] = useState<Record<string, { type: string; default: any }>>(
        initialData?.variables || {}
    );

    // Handle new connections
    const onConnect = useCallback(
        (connection: Connection) => {
            const newEdge = {
                ...connection,
                id: `e-${connection.source}-${connection.target}`,
                animated: true,
                style: { stroke: '#6366f1', strokeWidth: 2 },
            };
            setEdges((eds) => addEdge(newEdge as Edge, eds));
        },
        [setEdges]
    );

    // Handle node selection
    const onNodeClick = useCallback((_: React.MouseEvent, node: Node) => {
        setSelectedNode(node);
    }, []);

    // Add new node from palette
    const onAddNode = useCallback(
        (type: string, position: { x: number; y: number }) => {
            const nodeId = `node_${Date.now()}`;

            let newNode: Node = {
                id: nodeId,
                type,
                position,
                data: {},
            };

            // Set default data based on node type
            switch (type) {
                case 'sendMessage':
                    newNode.data = {
                        messageType: 'text',
                        content: '',
                        quickReplies: [],
                    };
                    break;
                case 'collectInput':
                    newNode.data = {
                        variableName: `input_${Date.now()}`,
                        timeout: 300,
                        timeoutAction: 'end',
                    };
                    break;
                case 'condition':
                    newNode.data = {
                        conditions: [],
                        defaultTargetNodeId: null,
                    };
                    break;
                case 'apiTrigger':
                    newNode.data = {
                        action: 'FETCH_PRODUCTS',
                        responseVariable: 'api_response',
                        onSuccess: null,
                        onError: null,
                    };
                    break;
            }

            setNodes((nds) => [...nds, newNode]);
        },
        [setNodes]
    );

    // Update node data
    const onNodeDataChange = useCallback(
        (nodeId: string, newData: any) => {
            setNodes((nds) =>
                nds.map((node) =>
                    node.id === nodeId ? { ...node, data: { ...node.data, ...newData } } : node
                )
            );
        },
        [setNodes]
    );

    // Delete selected node
    const onDeleteNode = useCallback(() => {
        if (selectedNode && selectedNode.id !== 'start') {
            setNodes((nds) => nds.filter((n) => n.id !== selectedNode.id));
            setEdges((eds) =>
                eds.filter((e) => e.source !== selectedNode.id && e.target !== selectedNode.id)
            );
            setSelectedNode(null);
        }
    }, [selectedNode, setNodes, setEdges]);

    // Save flow
    const handleSave = useCallback(() => {
        const flowData: FlowData = {
            flowId: flowId || `flow_${Date.now()}`,
            name: flowName || 'Untitled Flow',
            nodes,
            edges,
            variables: flowVariables,
        };
        onSave?.(flowData);
    }, [nodes, edges, flowVariables, flowId, flowName, onSave]);

    // Edge styling
    const edgeOptions = useMemo(
        () => ({
            style: { stroke: '#94a3b8', strokeWidth: 2 },
            markerEnd: {
                type: 'arrowclosed' as const,
                color: '#94a3b8',
            },
        }),
        []
    );

    return (
        <div className="flow-canvas-container" style={{ width: '100%', height: '100vh' }}>
            <ReactFlow
                nodes={nodes}
                edges={edges}
                onNodesChange={onNodesChange}
                onEdgesChange={onEdgesChange}
                onConnect={onConnect}
                onNodeClick={onNodeClick}
                nodeTypes={nodeTypes}
                defaultEdgeOptions={edgeOptions}
                fitView
                snapToGrid
                snapGrid={[16, 16]}
                className="flow-canvas"
            >
                {/* Control Panel */}
                <Panel position="top-left" className="flow-panel">
                    <NodePalette onAddNode={onAddNode} />
                </Panel>

                {/* Action Buttons */}
                <Panel position="top-right" className="flow-actions">
                    <div style={{ display: 'flex', gap: '8px' }}>
                        <button
                            onClick={onDeleteNode}
                            disabled={!selectedNode || selectedNode.id === 'start'}
                            className="flow-btn flow-btn-delete"
                            style={{
                                padding: '8px 16px',
                                borderRadius: '8px',
                                border: 'none',
                                background: selectedNode && selectedNode.id !== 'start' ? '#ef4444' : '#94a3b8',
                                color: 'white',
                                cursor: selectedNode && selectedNode.id !== 'start' ? 'pointer' : 'not-allowed',
                                fontWeight: 500,
                            }}
                        >
                            🗑️ Delete
                        </button>
                        <button
                            onClick={handleSave}
                            className="flow-btn flow-btn-save"
                            style={{
                                padding: '8px 16px',
                                borderRadius: '8px',
                                border: 'none',
                                background: 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
                                color: 'white',
                                cursor: 'pointer',
                                fontWeight: 500,
                            }}
                        >
                            💾 Save Flow
                        </button>
                    </div>
                </Panel>

                {/* Standard Controls */}
                <Controls
                    style={{
                        background: 'white',
                        borderRadius: '12px',
                        boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
                    }}
                />

                {/* Mini Map */}
                <MiniMap
                    nodeStrokeWidth={3}
                    style={{
                        background: '#f8fafc',
                        borderRadius: '12px',
                    }}
                    maskColor="rgba(0, 0, 0, 0.1)"
                />

                {/* Background Grid */}
                <Background
                    variant={BackgroundVariant.Dots}
                    gap={16}
                    size={1}
                    color="#e2e8f0"
                />
            </ReactFlow>

            {/* Selected Node Properties Panel */}
            {selectedNode && selectedNode.id !== 'start' && (
                <div
                    className="node-properties-panel"
                    style={{
                        position: 'absolute',
                        right: 16,
                        top: 80,
                        width: 320,
                        background: 'white',
                        borderRadius: '16px',
                        boxShadow: '0 10px 25px -5px rgba(0, 0, 0, 0.1)',
                        padding: '20px',
                        zIndex: 100,
                    }}
                >
                    <h3 style={{ margin: '0 0 16px', fontSize: '16px', fontWeight: 600 }}>
                        Node Properties
                    </h3>
                    <div style={{ fontSize: '14px', color: '#64748b' }}>
                        <p><strong>ID:</strong> {selectedNode.id}</p>
                        <p><strong>Type:</strong> {selectedNode.type}</p>
                        <pre style={{
                            background: '#f1f5f9',
                            padding: '12px',
                            borderRadius: '8px',
                            fontSize: '12px',
                            overflow: 'auto'
                        }}>
                            {JSON.stringify(selectedNode.data, null, 2)}
                        </pre>
                    </div>
                </div>
            )}
        </div>
    );
}

// Wrap with ReactFlowProvider
export function FlowCanvas(props: FlowCanvasProps) {
    return (
        <ReactFlowProvider>
            <FlowCanvasInner {...props} />
        </ReactFlowProvider>
    );
}

export default FlowCanvas;
