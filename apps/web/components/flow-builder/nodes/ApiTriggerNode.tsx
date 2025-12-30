'use client';

import React from 'react';
import { Handle, Position, NodeProps } from 'reactflow';

type ApiAction =
    | 'FETCH_PRODUCTS'
    | 'CREATE_ORDER'
    | 'GENERATE_PAYMENT_LINK'
    | 'SEND_EMAIL'
    | 'WEBHOOK'
    | 'CUSTOM';

interface ApiTriggerData {
    action: ApiAction;
    config?: Record<string, any>;
    responseVariable: string;
    onSuccess: string | null;
    onError: string | null;
}

const ACTION_INFO: Record<ApiAction, { label: string; icon: string; color: string }> = {
    FETCH_PRODUCTS: { label: 'Fetch Products', icon: '🛒', color: '#10b981' },
    CREATE_ORDER: { label: 'Create Order', icon: '📦', color: '#6366f1' },
    GENERATE_PAYMENT_LINK: { label: 'Payment Link', icon: '💳', color: '#8b5cf6' },
    SEND_EMAIL: { label: 'Send Email', icon: '📧', color: '#ec4899' },
    WEBHOOK: { label: 'Webhook', icon: '🔗', color: '#f59e0b' },
    CUSTOM: { label: 'Custom API', icon: '⚡', color: '#64748b' },
};

export function ApiTriggerNode({ data, selected }: NodeProps<ApiTriggerData>) {
    const actionInfo = ACTION_INFO[data.action] || ACTION_INFO.CUSTOM;

    return (
        <div
            style={{
                background: 'white',
                border: selected ? '2px solid #6366f1' : '1px solid #e2e8f0',
                borderRadius: '12px',
                padding: '16px',
                minWidth: '260px',
                boxShadow: selected
                    ? '0 0 0 2px rgba(99, 102, 241, 0.2)'
                    : '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
            }}
        >
            {/* Input Handle */}
            <Handle
                type="target"
                position={Position.Top}
                style={{
                    background: '#6366f1',
                    width: 12,
                    height: 12,
                    border: '2px solid white',
                }}
            />

            {/* Header */}
            <div
                style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '8px',
                    marginBottom: '12px',
                    paddingBottom: '12px',
                    borderBottom: '1px solid #f1f5f9',
                }}
            >
                <span
                    style={{
                        background: `linear-gradient(135deg, ${actionInfo.color} 0%, ${actionInfo.color}dd 100%)`,
                        padding: '6px 10px',
                        borderRadius: '8px',
                        fontSize: '16px',
                    }}
                >
                    {actionInfo.icon}
                </span>
                <div>
                    <div style={{ fontWeight: 600, fontSize: '14px', color: '#1e293b' }}>
                        API Trigger
                    </div>
                    <div style={{ fontSize: '12px', color: '#64748b' }}>
                        {actionInfo.label}
                    </div>
                </div>
            </div>

            {/* Response Variable */}
            <div
                style={{
                    background: '#f0fdf4',
                    borderRadius: '8px',
                    padding: '10px',
                    marginBottom: '8px',
                }}
            >
                <div style={{ fontSize: '11px', color: '#15803d', marginBottom: '4px' }}>
                    SAVE RESPONSE TO
                </div>
                <div
                    style={{
                        fontFamily: 'monospace',
                        fontSize: '13px',
                        color: '#166534',
                        fontWeight: 500,
                    }}
                >
                    ${`{${data.responseVariable || 'api_response'}}`}
                </div>
            </div>

            {/* Outcome Paths */}
            <div style={{ display: 'flex', gap: '8px', fontSize: '12px' }}>
                <div
                    style={{
                        flex: 1,
                        background: '#dcfce7',
                        color: '#166534',
                        padding: '6px 8px',
                        borderRadius: '6px',
                        textAlign: 'center',
                    }}
                >
                    ✓ Success
                </div>
                <div
                    style={{
                        flex: 1,
                        background: '#fee2e2',
                        color: '#991b1b',
                        padding: '6px 8px',
                        borderRadius: '6px',
                        textAlign: 'center',
                    }}
                >
                    ✗ Error
                </div>
            </div>

            {/* Success Output Handle */}
            <Handle
                type="source"
                position={Position.Bottom}
                id="success"
                style={{
                    left: '35%',
                    background: '#10b981',
                    width: 10,
                    height: 10,
                    border: '2px solid white',
                }}
            />

            {/* Error Output Handle */}
            <Handle
                type="source"
                position={Position.Bottom}
                id="error"
                style={{
                    left: '65%',
                    background: '#ef4444',
                    width: 10,
                    height: 10,
                    border: '2px solid white',
                }}
            />
        </div>
    );
}

export default ApiTriggerNode;
