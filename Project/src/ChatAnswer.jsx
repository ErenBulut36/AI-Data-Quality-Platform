import React from "react";
import ReactMarkdown from "react-markdown";

function ChatComment({ resultData }) {
    if (!resultData || !resultData.ai_analysis) return null;

    return (
        <div className="bg-blue-50 border-l-4 border-blue-500 p-6 rounded-lg mb-8 shadow-sm">
            <div className="flex items-center mb-4">
                <span className="text-2xl mr-2">✨</span>
                <h3 className="text-xl font-bold text-blue-900">AI Yorumu (Llama 3)</h3>
            </div>

            <div className="text-blue-800 text-sm leading-relaxed">
                <ReactMarkdown
                    components={{

                        ol: ({ node, ...props }) => <ol className="list-decimal pl-6 mb-4 space-y-1" {...props} />,
        
                        ul: ({ node, ...props }) => <ul className="list-disc pl-6 mb-4 space-y-1" {...props} />,
                
                        li: ({ node, ...props }) => <li className="pl-1" {...props} />,
                   
                        strong: ({ node, ...props }) => <strong className="font-extrabold text-blue-900" {...props} />,
                    
                        
                        p: ({ node, ...props }) => <p className="mb-3" {...props} />
                    }}
                >
                    {resultData.ai_analysis}
                </ReactMarkdown>
                
            </div>
        </div>
    );
}

export default ChatComment;