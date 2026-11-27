import React, { useState, useEffect, useRef } from "react";
import axios from "axios";

function ChatBox({ resultData }) {
    const [messages, setMessages] = useState([]);
    const [input, setInput] = useState("");
    const [isTyping, setIsTyping] = useState(false);
    const messagesEndRef = useRef(null);

    // Yeni mesaj geldiğinde otomatik aşağı kaydır
    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    const handleSendMessage = async (e) => {
        e.preventDefault();
        if (!input.trim()) return;

        const userMsg = { text: input, isUser: true };
        setMessages((prev) => [...prev, userMsg]);
        setInput("");
        setIsTyping(true);

        try {
            // Backend'deki /api/chat endpointine istek atıyoruz
            const response = await axios.post("http://localhost:8000/api/chat", {
                question: input,
                context: resultData.profile // Profil bilgilerini context olarak gönderiyoruz
            });

            const aiMsg = { text: response.data.answer, isUser: false };
            setMessages((prev) => [...prev, aiMsg]);
        } catch (error) {
            console.error("Chat Hatası:", error);
            setMessages((prev) => [...prev, { text: "Üzgünüm, şu an yanıt veremiyorum.", isUser: false }]);
        } finally {
            setIsTyping(false);
        }
    };

    return (
        <div className="bg-white rounded-xl shadow-lg border border-gray-200 flex flex-col h-[500px]">
            <div className="p-4 border-b bg-gray-50 rounded-t-xl">
                <h3 className="font-bold text-gray-700 flex items-center">
                    <span className="mr-2">💬</span> Veri Asistanına Sor
                </h3>
            </div>

            <div className="flex-1 overflow-y-auto p-4 space-y-4">
                {messages.length === 0 && (
                    <p className="text-center text-gray-400 text-sm mt-10">
                        Veri seti hakkında her şeyi sorabilirsiniz. <br /> Örn: "Hangi sütunlar en sorunlu?"
                    </p>
                )}
                {messages.map((msg, idx) => (
                    <div key={idx} className={`flex ${msg.isUser ? "justify-end" : "justify-start"}`}>
                        <div className={`max-w-[80%] p-3 rounded-2xl text-sm ${msg.isUser ? "bg-blue-600 text-white rounded-tr-none" : "bg-gray-100 text-gray-800 rounded-tl-none"
                            }`}>
                                <p className="px-0 mr-0" >
                                {msg.isUser ? "Siz: ":"AI:"}
                                </p>
                            {msg.text}
                        </div>
                    </div>
                ))}
                {isTyping && (
                    <div className="flex justify-start">
                        <div className="bg-gray-100 p-3 rounded-2xl text-xs text-gray-500 animate-pulse">
                            Asistan düşünüyor...
                        </div>
                    </div>
                )}
                <div ref={messagesEndRef} />
            </div>

            <form onSubmit={handleSendMessage} className="p-4 border-t flex space-x-2">
                <input
                    type="text"
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    placeholder="Soru yazın..."
                    className="flex-1 border rounded-full px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
                <button
                    type="submit"
                    disabled={isTyping}
                    className="bg-blue-600 text-white p-2 rounded-full hover:bg-blue-700 transition"
                >
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
                    </svg>
                </button>
            </form>
        </div>
    );
}

export default ChatBox;