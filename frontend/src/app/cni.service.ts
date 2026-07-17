import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface CNIResult {
  recto: Record<string, any>;
  verso: Record<string, any>;
  mrz_valid: boolean;
  duree_ms: number;
}

@Injectable({ providedIn: 'root' })
export class CniService {
  private base = 'http://localhost:8000';

  constructor(private http: HttpClient) {}

  extract(recto: File, verso: File, engine: 'easy' | 'paddle'): Observable<CNIResult> {
    const form = new FormData();
    form.append('recto', recto);
    form.append('verso', verso);
    const url = engine === 'easy' ? `${this.base}/extract` : `${this.base}/extract-paddle`;
    return this.http.post<CNIResult>(url, form);
  }
}
