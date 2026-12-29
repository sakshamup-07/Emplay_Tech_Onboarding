
import { Injectable, NgZone } from '@angular/core';
import { Subject } from 'rxjs';

export interface MessageSource {
  document_title: string | null;
  page: number | null;
}

export interface GatewayResponse {
  message?: string;
  error?: string;
  conversation_id?: number;
  sources?: MessageSource[];

  messages?: {
    id: number;
    role: 'user' | 'assistant';
    content: string;
    created_at: string;
  }[];

  data?: {
    id: number;
    role: 'user' | 'assistant';
    content: string;
    created_at: string;
    conversation_id: number;
  };
}

@Injectable({
  providedIn: 'root'
})
export class WebSocketService {

  private socket: WebSocket | null = null;

  private messageSubject = new Subject<GatewayResponse>();

  messages$ = this.messageSubject.asObservable();

  constructor(private ngZone: NgZone) {}

  connect(): Promise<void> {

    if (this.socket?.readyState === WebSocket.OPEN) {
      return Promise.resolve();
    }

    if (this.socket?.readyState === WebSocket.CONNECTING) {
      return Promise.reject(
        new Error('WebSocket connection is already in progress.')
      );
    }

    return new Promise((resolve, reject) => {

      const protocol =
        window.location.protocol === 'https:' ? 'wss:' : 'ws:';

      const url = `${protocol}//${window.location.host}/ws`;

      this.socket = new WebSocket(url);

      this.socket.onopen = () => {
        this.ngZone.run(() => {
          console.log('WebSocket connected.');
          resolve();
        });
      };

      this.socket.onmessage = (event) => {

        try {

          const response: GatewayResponse = JSON.parse(event.data);

          this.ngZone.run(() => {
            console.log('Gateway response:', response);
            this.messageSubject.next(response);
          });

        } catch (error) {

          console.error('Invalid WebSocket response:', error);

        }

      };

      this.socket.onerror = () => {
        this.ngZone.run(() => {
          reject(new Error('WebSocket connection failed.'));
        });
      };

      this.socket.onclose = () => {
        this.ngZone.run(() => {
          console.log('WebSocket disconnected.');
          this.socket = null;
        });
      };

    });
  }

  send(data: {
    action: 'send_message' | 'get_messages';
    conversation_id: number;
    content?: string;
  }): void {

    if (this.socket?.readyState !== WebSocket.OPEN) {
      throw new Error('WebSocket is not connected.');
    }

    this.socket.send(JSON.stringify(data));
  }

  disconnect(): void {

    if (this.socket) {
      this.socket.close();
      this.socket = null;
    }

  }
}
