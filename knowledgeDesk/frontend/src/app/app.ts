
import {
  Component,
  OnInit,
  inject,
  ChangeDetectorRef
} from '@angular/core';

import { FormsModule } from '@angular/forms';
import { DatePipe } from '@angular/common';
import { of } from 'rxjs';
import { catchError } from 'rxjs/operators';

import { AuthService } from './auth.service';
import { LoginComponent } from './login.component';

import {
  ConversationService,
  Conversation,
  ChatMessage
} from './conversation.service';

import {
  WebSocketService,
  GatewayResponse
} from './websocket.service';

import {
  DocumentService,
  UploadedDocument
} from './document.service';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [FormsModule, LoginComponent, DatePipe],
  templateUrl: './app.html',
  styleUrl: './app.css'
})
export class App implements OnInit {

  private authService = inject(AuthService);
  private conversationService = inject(ConversationService);
  private webSocketService = inject(WebSocketService);
  private documentService = inject(DocumentService);
  private cdr = inject(ChangeDetectorRef);

  private gatewayConnection: Promise<void> | null = null;
  private pendingMessageContent = '';

  isAuthenticated = false;
  username = '';

  conversations: Conversation[] = [];
  activeConversationId: number | null = null;

  messages: ChatMessage[] = [];

  question = '';

  isLoadingConversations = false;
  isLoadingMessages = false;
  isSendingMessage = false;

  errorMessage = '';

  // Theme

  theme: 'light' | 'dark' = 'light';

  // Document section

  activeView: 'chat' | 'documents' = 'chat';

  documents: UploadedDocument[] = [];

  documentTitle = '';
  documentDescription = '';
  selectedFile: File | null = null;

  isUploadingDocument = false;
  isLoadingDocuments = false;

  documentStatusMessage = '';
  documentErrorMessage = '';

  ngOnInit(): void {

    // Restore the previously selected theme.
    this.theme =
      localStorage.getItem('knowledgedesk-theme') === 'dark'
        ? 'dark'
        : 'light';

    this.webSocketService.messages$.subscribe(response => {
      this.handleGatewayResponse(response);
    });

    this.authService.getCurrentUser()
      .pipe(
        catchError(() => of(null))
      )
      .subscribe(user => {

        if (user) {

          this.username = user.username;
          this.isAuthenticated = true;

          this.connectGateway().catch(error => {
            console.error('Gateway connection failed:', error);
          });

          this.loadConversations();
        }

      });
  }

  // Theme methods

  toggleTheme(): void {

    this.theme = this.theme === 'light' ? 'dark' : 'light';

    localStorage.setItem('knowledgedesk-theme', this.theme);
  }

  connectGateway(): Promise<void> {

    if (!this.gatewayConnection) {

      this.gatewayConnection = this.webSocketService.connect()
        .catch(error => {

          this.gatewayConnection = null;

          throw error;
        });

    }

    return this.gatewayConnection;
  }

  onLoginSuccess(username: string): void {

    this.username = username;
    this.isAuthenticated = true;

    this.connectGateway().catch(error => {
      console.error('Gateway connection failed:', error);
    });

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

        this.activeView = 'chat';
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

    this.activeView = 'chat';
    this.activeConversationId = conversationId;
    this.isLoadingMessages = true;
    this.question = '';
    this.errorMessage = '';

    this.conversationService.getMessages(conversationId).subscribe({

      next: (response) => {

        if (this.activeConversationId !== conversationId) {
          return;
        }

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

        this.cdr.detectChanges();

      },

      error: (error) => {

        this.isLoadingMessages = false;

        this.errorMessage =
          error.error?.error || 'Could not load messages.';

        this.cdr.detectChanges();

        console.error('Message loading failed:', error);

      }

    });
  }

  sendMessage(): void {

    const content = this.question.trim();
    const conversationId = this.activeConversationId;

    if (
      !content ||
      conversationId === null ||
      this.isSendingMessage
    ) {
      return;
    }

    this.isSendingMessage = true;
    this.pendingMessageContent = content;
    this.errorMessage = '';

    this.sendThroughGateway(conversationId, content)
      .catch(error => {

        this.isSendingMessage = false;

        this.question = this.pendingMessageContent;
        this.pendingMessageContent = '';

        this.errorMessage =
          'Could not send message. Check the gateway connection.';

        console.error('Message sending failed:', error);

        this.cdr.detectChanges();

      });
  }

  private async sendThroughGateway(
    conversationId: number,
    content: string
  ): Promise<void> {

    await this.connectGateway();

    try {

      this.webSocketService.send({
        action: 'send_message',
        conversation_id: conversationId,
        content
      });

    } catch (error) {

      this.gatewayConnection = null;

      await this.connectGateway();

      this.webSocketService.send({
        action: 'send_message',
        conversation_id: conversationId,
        content
      });

    }
  }

  private handleGatewayResponse(response: GatewayResponse): void {

    if (!this.isAuthenticated) {
      return;
    }

    if (response.error) {

      this.errorMessage = response.error;

      this.isSendingMessage = false;
      this.pendingMessageContent = '';

      this.cdr.detectChanges();

      return;
    }

    if (!response.data) {
      return;
    }

    const savedMessage = response.data;

    if (savedMessage.conversation_id === this.activeConversationId) {

      this.messages = this.messages.filter(
        message => message.id !== 0
      );

      this.messages.push({
        id: savedMessage.id,
        role: savedMessage.role,
        content: savedMessage.content,
        created_at: savedMessage.created_at
      });

    }

    // User message has been saved.
    if (savedMessage.role === 'user') {

      this.question = '';
      this.cdr.detectChanges();

      // Keep waiting for the assistant response.
      return;
    }

    // Assistant response has arrived.
    if (savedMessage.role === 'assistant') {

      this.isSendingMessage = false;
      this.pendingMessageContent = '';

      console.log('AI sources:', response.sources || []);

      this.cdr.detectChanges();
    }
  }

  // Document section methods

  openDocuments(): void {

    this.activeView = 'documents';

    this.documentStatusMessage = '';
    this.documentErrorMessage = '';

    this.loadDocuments();
  }

  openChat(): void {
    this.activeView = 'chat';
  }

  loadDocuments(): void {

    this.isLoadingDocuments = true;
    this.documentErrorMessage = '';

    this.documentService.getDocuments().subscribe({

      next: (response) => {

        this.documents = response.documents;
        this.isLoadingDocuments = false;

        this.cdr.detectChanges();

      },

      error: (error) => {

        this.isLoadingDocuments = false;

        this.documentErrorMessage =
          error.error?.error || 'Could not load documents.';

        console.error('Document loading failed:', error);

        this.cdr.detectChanges();

      }

    });
  }

  onFileSelected(event: Event): void {

    const input = event.target as HTMLInputElement;

    this.selectedFile = input.files?.[0] || null;

    this.documentStatusMessage = '';
    this.documentErrorMessage = '';
  }

  uploadDocument(): void {

    if (
      !this.documentTitle.trim() ||
      !this.selectedFile ||
      this.isUploadingDocument
    ) {
      return;
    }

    this.isUploadingDocument = true;

    this.documentStatusMessage = '';
    this.documentErrorMessage = '';

    this.documentService.uploadDocument(
      this.documentTitle.trim(),
      this.documentDescription.trim(),
      this.selectedFile
    ).subscribe({

      next: (response) => {

        this.isUploadingDocument = false;

        this.documentStatusMessage = response.message;

        this.documentTitle = '';
        this.documentDescription = '';
        this.selectedFile = null;

        this.loadDocuments();

        this.cdr.detectChanges();

      },

      error: (error) => {

        this.isUploadingDocument = false;

        this.documentErrorMessage =
          error.error?.error || 'Document upload failed.';

        console.error('Document upload failed:', error);

        this.cdr.detectChanges();

      }

    });
  }

  logout(): void {

    this.authService.logout().subscribe({

      next: () => {

        this.webSocketService.disconnect();
        this.gatewayConnection = null;

        this.isAuthenticated = false;
        this.username = '';

        this.conversations = [];
        this.activeConversationId = null;

        this.messages = [];
        this.question = '';
        this.errorMessage = '';

        this.isSendingMessage = false;
        this.pendingMessageContent = '';

        this.activeView = 'chat';

        this.documents = [];
        this.documentTitle = '';
        this.documentDescription = '';
        this.selectedFile = null;

        this.documentStatusMessage = '';
        this.documentErrorMessage = '';

        this.isUploadingDocument = false;

      },

      error: (error) => {
        console.error('Logout failed:', error);
      }

    });
  }
}
