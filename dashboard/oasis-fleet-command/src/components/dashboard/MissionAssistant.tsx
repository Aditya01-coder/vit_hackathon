import { useChat } from '@ai-sdk/react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Bot, User, Send, Sparkles } from 'lucide-react';
import { cn } from '@/lib/utils';

export function MissionAssistant() {
  const { messages, input, handleInputChange, handleSubmit, isLoading } = useChat({
    api: '/api/chat',
    initialMessages: [
      {
        id: '1',
        role: 'system',
        content: 'You are the OASIS Mission Assistant. You help the Remote Operations Commander (ROC) with model selection, telemetry analysis, and emergency protocols based on OASIS-SOP-001.',
      },
      {
        id: '2',
        role: 'assistant',
        content: 'Commander, I am ready to assist. Environmental variables are logged. How can I help with the current mission?',
      },
    ],
  });

  return (
    <Card className="bg-zinc-900 border-zinc-800 flex flex-col h-[500px]">
      <CardHeader className="pb-4 border-b border-zinc-800">
        <CardTitle className="text-sm font-bold text-zinc-100 flex items-center gap-2">
          <Sparkles className="w-4 h-4 text-orange-500" />
          Mission Assistant
        </CardTitle>
      </CardHeader>
      <CardContent className="flex-1 flex flex-col p-0 overflow-hidden">
        <ScrollArea className="flex-1 p-4">
          <div className="space-y-4">
            {messages.filter(m => m.role !== 'system').map((m) => (
              <div
                key={m.id}
                className={cn(
                  "flex gap-3 text-sm",
                  m.role === 'user' ? "flex-row-reverse" : "flex-row"
                )}
              >
                <div className={cn(
                  "w-8 h-8 rounded-full flex items-center justify-center shrink-0",
                  m.role === 'user' ? "bg-zinc-800" : "bg-orange-600/20 text-orange-500"
                )}>
                  {m.role === 'user' ? <User className="w-4 h-4" /> : <Bot className="w-4 h-4" />}
                </div>
                <div className={cn(
                  "px-3 py-2 rounded-lg max-w-[80%]",
                  m.role === 'user' ? "bg-zinc-800 text-zinc-100" : "bg-zinc-900 border border-zinc-800 text-zinc-300"
                )}>
                  {m.content}
                </div>
              </div>
            ))}
          </div>
        </ScrollArea>
        <form onSubmit={handleSubmit} className="p-4 border-t border-zinc-800 flex gap-2">
          <Input
            value={input}
            onChange={handleInputChange}
            placeholder="Ask about SOP-001 or telemetry..."
            className="bg-zinc-950 border-zinc-800 text-sm h-9"
          />
          <Button type="submit" size="icon" disabled={isLoading} className="bg-orange-600 hover:bg-orange-700 h-9 w-9 shrink-0">
            <Send className="w-4 h-4" />
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}
