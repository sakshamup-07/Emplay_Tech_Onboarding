
import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface UploadedDocument {
  id: number;
  title: string;
  description: string;
  uploaded_by: string | null;
  uploaded_at: string;
}

export interface DocumentListResponse {
  count: number;
  documents: UploadedDocument[];
}

export interface DocumentUploadResponse {
  message: string;
  indexed: boolean;
  document?: {
    id: number;
    title: string;
    file?: string;
    pages?: number;
    chunks?: number;
  };
  document_id?: number;
}

@Injectable({
  providedIn: 'root'
})
export class DocumentService {

  private http = inject(HttpClient);

  getDocuments(): Observable<DocumentListResponse> {
    return this.http.get<DocumentListResponse>('/api/documents/');
  }

  uploadDocument(
    title: string,
    description: string,
    file: File
  ): Observable<DocumentUploadResponse> {

    const formData = new FormData();

    formData.append('title', title);
    formData.append('description', description);
    formData.append('file', file);

    return this.http.post<DocumentUploadResponse>(
      '/api/documents/',
      formData
    );
  }
}
