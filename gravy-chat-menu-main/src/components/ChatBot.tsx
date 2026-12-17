
import { useEffect, useRef, useState } from "react";
import { MessageCircle, X, Send, Bot } from "lucide-react";
import { v4 as uuidv4 } from "uuid";
import { apiUrl } from "@/lib/api";

interface Message {
  id: string;
  text: string;
  sender: "user" | "bot";
  timestamp: Date;
}

interface ChatBotProps {
  user: { name: string; email: string } | null;
}

const ChatBot = ({ user }: ChatBotProps) => {
  const [open, setOpen] = useState(false);

  const [messages, setMessages] = useState<Message[]>([
    {
      id: "welcome",
      text: "Karibu! I'm your K'Osewe restaurant assistant. Ask me about our food, location, bookings or anything else.",
      sender: "bot",
      timestamp: new Date(),
    },
  ]);

  const [inputValue, setInputValue] = useState("");
  const [isTyping, setIsTyping] = useState(false);

  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    let sid =
      sessionStorage.getItem("fsog_session_id") ||
      localStorage.getItem("fsog_session_id");

    if (!sid) {
      sid = sessionStorage.getItem("kosewe_session_id");

      if (!sid) {
        sid = uuidv4();
        sessionStorage.setItem("kosewe_session_id", sid);
      }
    }
  }, []);

  useEffect(() => {
    scrollRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, open]);

  const handleSend = async () => {
    const message = inputValue.trim();

    if (!message || isTyping) return;

    setMessages((prev) => [
      ...prev,
      {
        id: uuidv4(),
        text: message,
        sender: "user",
        timestamp: new Date(),
      },
    ]);

    setInputValue("");
    setIsTyping(true);

    try {
      let sid =
        sessionStorage.getItem("fsog_session_id") ||
        localStorage.getItem("fsog_session_id");

      if (!sid) {
        sid = sessionStorage.getItem("kosewe_session_id") || uuidv4();
        sessionStorage.setItem("kosewe_session_id", sid);
      }

      const storedName =
        sessionStorage.getItem(`user_name_${sid}`) ||
        localStorage.getItem(`user_name_${sid}`);

      const storedEmail =
        sessionStorage.getItem(`user_email_${sid}`) ||
        localStorage.getItem(`user_email_${sid}`);

      const response = await fetch(apiUrl("/chatbot"), {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          message,
          session_id: sid,
          name: user?.name || storedName || "Guest",
          email: user?.email || storedEmail || "guest@example.com",
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "The assistant is unavailable.");
      }

      setMessages((prev) => [
        ...prev,
        {
          id: uuidv4(),
          text: data.response || "I couldn't prepare an answer.",
          sender: "bot",
          timestamp: new Date(),
        },
      ]);
    } catch (error) {
      console.error("Chatbot error:", error);

      setMessages((prev) => [
        ...prev,
        {
          id: uuidv4(),
          text: "I can't reach the assistant right now. Please check that the backend is running and try again.",
          sender: "bot",
          timestamp: new Date(),
        },
      ]);
    } finally {
      setIsTyping(false);
    }
  };

  return (
    <div className="fixed bottom-5 right-5 z-[100]">
      {open && (
        <section className="mb-3 flex h-[min(590px,75vh)] w-[min(370px,calc(100vw-2rem))] flex-col overflow-hidden rounded-3xl border bg-card shadow-2xl animate-in slide-in-from-bottom-4">
          <header className="flex items-center justify-between bg-gradient-to-r from-primary to-accent px-4 py-4 text-primary-foreground">
            <div className="flex items-center gap-3">
              <div className="rounded-full bg-white/20 p-2">
                <Bot />
              </div>

              <div>
                <h2 className="font-bold">K'Osewe Assistant</h2>
                <p className="text-xs opacity-85">
                  Restaurant help · AI powered
                </p>
              </div>
            </div>

            <button
              onClick={() => setOpen(false)}
              aria-label="Close chat"
              className="rounded-full p-2 hover:bg-white/20"
            >
              <X size={20} />
            </button>
          </header>

          <div className="flex-1 space-y-3 overflow-y-auto bg-background p-4">
            {messages.map((m) => (
              <div
                key={m.id}
                className={`flex ${
                  m.sender === "user" ? "justify-end" : "justify-start"
                }`}
              >
                <div
                  className={`max-w-[88%] rounded-2xl px-3 py-2 text-sm leading-relaxed ${
                    m.sender === "user"
                      ? "rounded-br-sm bg-primary text-primary-foreground"
                      : "rounded-bl-sm bg-secondary text-secondary-foreground"
                  }`}
                >
                  {m.text}

                  <div className="mt-1 text-[10px] opacity-60">
                    {m.timestamp.toLocaleTimeString([], {
                      hour: "2-digit",
                      minute: "2-digit",
                    })}
                  </div>
                </div>
              </div>
            ))}

            {isTyping && (
              <div className="flex gap-1 rounded-2xl bg-secondary px-4 py-3 w-fit">
                <i className="typing-dot" />
                <i className="typing-dot delay-150" />
                <i className="typing-dot delay-300" />
              </div>
            )}

            <div ref={scrollRef} />
          </div>

          <div className="flex gap-2 border-t bg-card p-3">
            <input
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && handleSend()}
              placeholder="Ask us anything..."
              className="min-w-0 flex-1 rounded-full border bg-background px-4 py-2 text-sm outline-none focus:ring-2 focus:ring-primary"
            />

            <button
              onClick={handleSend}
              disabled={!inputValue.trim() || isTyping}
              className="rounded-full bg-primary p-3 text-primary-foreground disabled:opacity-50"
            >
              <Send size={17} />
            </button>
          </div>
        </section>
      )}

      <button
        onClick={() => setOpen((v) => !v)}
        aria-label="Open restaurant assistant"
        className="ml-auto flex h-14 w-14 items-center justify-center rounded-full bg-primary text-primary-foreground shadow-xl transition hover:scale-105 hover:shadow-2xl"
      >
        {open ? <X /> : <MessageCircle size={25} />}
      </button>
    </div>
  );
};

export default ChatBot;
