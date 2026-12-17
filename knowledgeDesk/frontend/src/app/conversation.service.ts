
import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface Conversation {
  id: number;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface ConversationListResponse {
  count: number;
  conversations: Conversation[];
}

export interface ConversationCreateResponse {
  message: string;
  conversation_id: number;
  title: string;
}

export interface ChatMessage {
  id: number;
  role: 'user' | 'assistant';
  content: string;
  created_at?: string;
}

export interface ConversationMessagesResponse {
  conversation_id: number;
  messages: ChatMessage[];
}

@Injectable({
  providedIn: 'root'
})
export class ConversationService {

  private http = inject(HttpClient);

  getConversations(): Observable<ConversationListResponse> {
    return this.http.get<ConversationListResponse>(
      '/api/conversations/'
    );
  }

  createConversation(title: string): Observable<ConversationCreateResponse> {
    return this.http.post<ConversationCreateResponse>(
      '/api/conversations/',
      { title }
    );
  }
  deleteConversation(conversationId: number): Observable<{ message: string }> {
  return this.http.delete<{ message: string }>(
    `/api/conversations/${conversationId}/delete/`
  );
  }

  getMessages(conversationId: number): Observable<ConversationMessagesResponse> {
    return this.http.get<ConversationMessagesResponse>(
      `/api/conversations/${conversationId}/messages/`
    );
  }
}
