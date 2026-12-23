export interface When { y: number; m?: number; d?: number; y2?: number; ca?: 1; cal?: 'J'; note?: string }
export interface Doc { id: string; kind: string; title: string; date: When; src: string; aud?: string; ev?: string; to?: string; place?: string; asker?: string; note?: string; paras: string[]; tags?: string[] }
/** One answerable piece: a run of sentences by the witness inside one document. */
export interface Passage { doc: number; para: number; sents: string[]; asked?: string }
export interface Pack { id: string; docs: Omit<Doc, 'paras' | 'tags'>[]; pas: Passage[] }
