
import { Component, OnInit, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { of } from 'rxjs';
import { catchError } from 'rxjs/operators';

import { AuthService } from './auth.service';
import { LoginComponent } from './login.component';

import {
  ConversationService,
  Conversation,
  ChatMessage
} from './conversation.service';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [FormsModule, LoginComponent],
  templateUrl: './app.html',
  styleUrl: './app.css'
})
export class App implements OnInit {

  private authService = inject(AuthService);
  private conversationService = inject(ConversationService);

  isAuthenticated = false;
  username = '';

  conversations: Conversation[] = [];
  activeConversationId: number | null = null;

  messages: ChatMessage[] = [];

  question = '';

  isLoadingConversations = false;
  isLoadingMessages = false;
  errorMessage = '';

  ngOnInit(): void {

    this.authService.getCurrentUser()
      .pipe(
        catchError(() => of(null))
      )
      .subscribe(user => {

        if (user) {
          this.username = user.username;
          this.isAuthenticated = true;

          this.loadConversations();
        }

      });
  }

  onLoginSuccess(username: string): void {

    this.username = username;
    this.isAuthenticated = true;

    this.loadConversations();
  }

  loadConversations(selectId?: number): void {

    this.isLoadingConversations = true;
    this.errorMessage = '';

    this.conversationService.getConversations().subscribe({

      next: (response) => {

        this.conversations = response.conversations;
        this.isLoadingConversations = false;

        if (this.conversations.length === 0) {

          this.activeConversationId = null;
          this.messages = [];

          return;
        }

        const selectedId = selectId ??
          (
            this.conversations.some(
              conversation => conversation.id === this.activeConversationId
            )
              ? this.activeConversationId
              : this.conversations[0].id
          );

        if (selectedId !== null) {
          this.selectConversation(selectedId);
        }

      },

      error: (error) => {

        this.isLoadingConversations = false;

        this.errorMessage =
          error.error?.error || 'Could not load conversations.';

        console.error('Conversation loading failed:', error);

      }

    });
  }
  deleteConversation(conversationId: number): void {

  const confirmed = confirm(
    'Are you sure you want to delete this conversation?'
  );

  if (!confirmed) {
    return;
  }

  this.conversationService.deleteConversation(conversationId)
    .subscribe({

      next: () => {

        this.conversations = this.conversations.filter(
          conversation => conversation.id !== conversationId
        );

        if (this.activeConversationId === conversationId) {
          this.activeConversationId = null;
          this.messages = [];
        }

        if (this.conversations.length > 0) {
          this.selectConversation(this.conversations[0].id);
        }

      },

      error: (error) => {
        this.errorMessage =
          error.error?.error || 'Could not delete conversation.';

        console.error('Delete failed:', error);
      }

    });
  }
  createConversation(): void {

    this.errorMessage = '';

    this.conversationService.createConversation(
      'New Conversation'
    ).subscribe({

      next: (response) => {

        this.loadConversations(response.conversation_id);

      },

      error: (error) => {

        this.errorMessage =
          error.error?.error || 'Could not create conversation.';

        console.error('Conversation creation failed:', error);

      }

    });
  }

  selectConversation(conversationId: number): void {

    this.activeConversationId = conversationId;
    this.isLoadingMessages = true;
    this.question = '';
    this.errorMessage = '';

    this.conversationService.getMessages(
      conversationId
    ).subscribe({

      next: (response) => {

        this.messages = response.messages;

        if (this.messages.length === 0) {
          this.messages = [
            {
              id: 0,
              role: 'assistant',
              content: 'This conversation is empty. Ask KnowledgeDesk a question!'
            }
          ];
        }

        this.isLoadingMessages = false;

      },

      error: (error) => {

        this.isLoadingMessages = false;

        this.errorMessage =
          error.error?.error || 'Could not load messages.';

        console.error('Message loading failed:', error);

      }

    });
  }

  logout(): void {

    this.authService.logout().subscribe({

      next: () => {

        this.isAuthenticated = false;
        this.username = '';

        this.conversations = [];
        this.activeConversationId = null;

        this.messages = [];
        this.question = '';
        this.errorMessage = '';

      },

      error: (error) => {
        console.error('Logout failed:', error);
      }

    });
  }

  sendMessage(): void {

    const content = this.question.trim();

    if (!content || this.activeConversationId === null) {
      return;
    }

    // Temporary response until WebSocket + AI integration.
    this.messages.push({
      id: Date.now(),
      role: 'user',
      content
    });

    this.messages.push({
      id: Date.now() + 1,
      role: 'assistant',
      content: 'Message received. AI and WebSocket integration is coming next!'
    });

    this.question = '';
  }
}
