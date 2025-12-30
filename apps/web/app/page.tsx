'use client';

import { FlowCanvas } from "@/components/flow-builder/FlowCanvas";

export default function Home() {
    const handleSave = (flowData: any) => {
        console.log("Flow saved:", flowData);
        // In production, this would call the API to save the flow
    };

    return (
        <main className="min-h-screen">
            {/* Header */}
            <header className="fixed top-0 left-0 right-0 z-50 bg-white/80 backdrop-blur-md border-b border-gray-200">
                <div className="max-w-7xl mx-auto px-4 py-3 flex items-center justify-between">
                    <div className="flex items-center gap-3">
                        <span className="text-2xl">🤖</span>
                        <div>
                            <h1 className="font-bold text-lg text-gray-900">WaBot</h1>
                            <p className="text-xs text-gray-500">Visual Flow Builder</p>
                        </div>
                    </div>
                    <nav className="flex items-center gap-4">
                        <a href="/inbox" className="text-sm text-gray-600 hover:text-gray-900">
                            💬 Inbox
                        </a>
                        <a href="/knowledge" className="text-sm text-gray-600 hover:text-gray-900">
                            📚 Knowledge Base
                        </a>
                        <a href="/analytics" className="text-sm text-gray-600 hover:text-gray-900">
                            📊 Analytics
                        </a>
                    </nav>
                </div>
            </header>

            {/* Flow Canvas */}
            <div className="pt-16">
                <FlowCanvas
                    flowId="demo-flow"
                    flowName="Welcome Flow"
                    onSave={handleSave}
                />
            </div>
        </main>
    );
}
