import client from './client';
import { Ontology, OntNode } from '@/types/ontology';

export async function fetchOntology(): Promise<Ontology> {
  const response = await client.get<Ontology>('/api/ontology/all');
  return response.data;
}

export async function addOntologyNode(node: OntNode): Promise<{ message: string; node: OntNode }> {
  const response = await client.post<{ message: string; node: OntNode }>('/api/ontology/add', node);
  return response.data;
}

export async function addOntologyLink(fromId: string, toId: string, label: string): Promise<{ message: string; from: string; to: string; label: string }> {
  const response = await client.post('/api/ontology/link', { from_id: fromId, to_id: toId, label });
  return response.data;
}
