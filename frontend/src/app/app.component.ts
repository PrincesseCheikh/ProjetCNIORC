import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { HttpClientModule } from '@angular/common/http';
import { CniService, CNIResult } from './cni.service';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, HttpClientModule],
  templateUrl: './app.component.html',
  styleUrl: './app.component.css'
})
export class AppComponent {
  rectoFile: File | null = null;
  versoFile: File | null = null;
  rectoPreview: string | null = null;
  versoPreview: string | null = null;

  easyResult: CNIResult | null = null;
  paddleResult: CNIResult | null = null;
  easyError: string | null = null;
  paddleError: string | null = null;
  easyLoading = false;
  paddleLoading = false;

  activeTab: 'easy' | 'paddle' = 'easy';

  constructor(private cni: CniService) {}

  onRecto(e: Event) {
    const f = (e.target as HTMLInputElement).files?.[0];
    if (f) { this.rectoFile = f; this.rectoPreview = URL.createObjectURL(f); }
  }

  onVerso(e: Event) {
    const f = (e.target as HTMLInputElement).files?.[0];
    if (f) { this.versoFile = f; this.versoPreview = URL.createObjectURL(f); }
  }

  canSubmit() { return this.rectoFile && this.versoFile; }

  extract(engine: 'easy' | 'paddle') {
    if (!this.rectoFile || !this.versoFile) return;
    if (engine === 'easy') {
      this.easyLoading = true; this.easyError = null; this.easyResult = null;
    } else {
      this.paddleLoading = true; this.paddleError = null; this.paddleResult = null;
    }
    this.cni.extract(this.rectoFile, this.versoFile, engine).subscribe({
      next: (r) => {
        if (engine === 'easy') { this.easyResult = r; this.easyLoading = false; }
        else { this.paddleResult = r; this.paddleLoading = false; }
        this.activeTab = engine;
      },
      error: (e) => {
        const msg = e.error?.detail || 'Erreur serveur';
        if (engine === 'easy') { this.easyError = msg; this.easyLoading = false; }
        else { this.paddleError = msg; this.paddleLoading = false; }
      }
    });
  }

  extractBoth() { this.extract('easy'); this.extract('paddle'); }

  fields(obj: Record<string, any>) {
    return Object.entries(obj).filter(([k]) => k !== 'numero_cni');
  }

  score(result: CNIResult): string {
    const all = { ...result.recto, ...result.verso };
    const total = Object.keys(all).length;
    const found = Object.values(all).filter(v => v !== null && v !== undefined).length;
    return `${found}/${total}`;
  }

  scorePercent(result: CNIResult): number {
    const all = { ...result.recto, ...result.verso };
    const total = Object.keys(all).length;
    const found = Object.values(all).filter(v => v !== null && v !== undefined).length;
    return Math.round((found / total) * 100);
  }
}
