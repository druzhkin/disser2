// Типы для онтологической модели

export type OntNode = {
  id: string;
  label: string;
  type: 'Участок' | 'Функция' | 'Инфраструктура' | 'Связь';
  attributes: Record<string, any>;
  relations: string[];
};

export type Ontology = {
  nodes: OntNode[];
  edges: Array<{
    from: string;
    to: string;
    label: string;
  }>;
};

export type OntologyResponse = Ontology;
