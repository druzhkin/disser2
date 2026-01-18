import { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { fetchOntology, addOntologyNode, addOntologyLink } from '@/api/ontology';
import { Ontology, OntNode } from '@/types/ontology';
import { Loader2, Plus, Link, Network } from 'lucide-react';

export default function OntologyView() {
  const [ontology, setOntology] = useState<Ontology | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Форма для нового узла
  const [newNode, setNewNode] = useState<Partial<OntNode>>({
    label: '',
    type: 'Участок',
    attributes: {},
    relations: []
  });

  // Форма для новой связи
  const [newLink, setNewLink] = useState({
    fromId: '',
    toId: '',
    label: ''
  });

  // Загрузка онтологии
  const loadOntology = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchOntology();
      setOntology(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Ошибка загрузки онтологии');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadOntology();
  }, []);

  // Добавление узла
  const handleAddNode = async () => {
    if (!newNode.label || !newNode.type) return;

    try {
      const node: OntNode = {
        id: Date.now().toString(),
        label: newNode.label,
        type: newNode.type as any,
        attributes: newNode.attributes || {},
        relations: []
      };

      await addOntologyNode(node);
      await loadOntology(); // Перезагрузка

      // Сброс формы
      setNewNode({
        label: '',
        type: 'Участок',
        attributes: {},
        relations: []
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Ошибка добавления узла');
    }
  };

  // Добавление связи
  const handleAddLink = async () => {
    if (!newLink.fromId || !newLink.toId || !newLink.label) return;

    try {
      await addOntologyLink(newLink.fromId, newLink.toId, newLink.label);
      await loadOntology(); // Перезагрузка

      // Сброс формы
      setNewLink({
        fromId: '',
        toId: '',
        label: ''
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Ошибка добавления связи');
    }
  };

  return (
    <div className="max-w-7xl mx-auto space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-900">Онтология территории</h1>
        <Button onClick={loadOntology} disabled={loading}>
          {loading ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : <Network className="mr-2 h-4 w-4" />}
          Обновить
        </Button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Узлы онтологии */}
        <Card>
          <CardHeader>
            <CardTitle>Узлы онтологии</CardTitle>
          </CardHeader>
          <CardContent>
            {ontology?.nodes && ontology.nodes.length > 0 ? (
              <div className="space-y-3 max-h-96 overflow-y-auto">
                {ontology.nodes.map((node) => (
                  <div key={node.id} className="p-3 border rounded-lg">
                    <div className="flex items-center justify-between">
                      <div>
                        <strong className="text-sm font-medium">{node.label}</strong>
                        <span className="ml-2 text-xs text-gray-500 bg-gray-100 px-2 py-1 rounded">
                          {node.type}
                        </span>
                      </div>
                    </div>
                    {Object.keys(node.attributes).length > 0 && (
                      <div className="mt-2 text-xs text-gray-600">
                        {Object.entries(node.attributes).map(([key, value]) => (
                          <div key={key}>{key}: {String(value)}</div>
                        ))}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-gray-500 text-center py-4">Нет узлов</p>
            )}
          </CardContent>
        </Card>

        {/* Связи */}
        <Card>
          <CardHeader>
            <CardTitle>Связи между узлами</CardTitle>
          </CardHeader>
          <CardContent>
            {ontology?.edges && ontology.edges.length > 0 ? (
              <div className="space-y-2 max-h-96 overflow-y-auto">
                {ontology.edges.map((edge, index) => {
                  const fromNode = ontology.nodes.find(n => n.id === edge.from);
                  const toNode = ontology.nodes.find(n => n.id === edge.to);
                  return (
                    <div key={index} className="flex items-center space-x-2 p-2 bg-gray-50 rounded">
                      <Link className="h-4 w-4 text-gray-500" />
                      <span className="text-sm">
                        <strong>{fromNode?.label}</strong> → <strong>{toNode?.label}</strong>
                        <span className="ml-2 text-gray-500">({edge.label})</span>
                      </span>
                    </div>
                  );
                })}
              </div>
            ) : (
              <p className="text-gray-500 text-center py-4">Нет связей</p>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Добавление узла */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center">
            <Plus className="mr-2 h-5 w-5" />
            Добавить узел
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="space-y-2">
              <Label htmlFor="nodeLabel">Название</Label>
              <Input
                id="nodeLabel"
                value={newNode.label || ''}
                onChange={(e) => setNewNode({ ...newNode, label: e.target.value })}
                placeholder="Название узла"
              />
            </div>

            <div className="space-y-2">
              <Label htmlFor="nodeType">Тип</Label>
              <Select
                value={newNode.type}
                onValueChange={(value: 'Участок' | 'Функция' | 'Инфраструктура' | 'Связь') =>
                  setNewNode({ ...newNode, type: value })
                }
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="Участок">Участок</SelectItem>
                  <SelectItem value="Функция">Функция</SelectItem>
                  <SelectItem value="Инфраструктура">Инфраструктура</SelectItem>
                  <SelectItem value="Связь">Связь</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <div className="flex items-end">
              <Button onClick={handleAddNode} disabled={!newNode.label}>
                Добавить узел
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Добавление связи */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center">
            <Link className="mr-2 h-5 w-5" />
            Добавить связь
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="space-y-2">
              <Label>От узла</Label>
              <Select value={newLink.fromId} onValueChange={(value) => setNewLink({ ...newLink, fromId: value })}>
                <SelectTrigger>
                  <SelectValue placeholder="Выберите узел" />
                </SelectTrigger>
                <SelectContent>
                  {ontology?.nodes.map((node) => (
                    <SelectItem key={node.id} value={node.id}>
                      {node.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-2">
              <Label>К узлу</Label>
              <Select value={newLink.toId} onValueChange={(value) => setNewLink({ ...newLink, toId: value })}>
                <SelectTrigger>
                  <SelectValue placeholder="Выберите узел" />
                </SelectTrigger>
                <SelectContent>
                  {ontology?.nodes.map((node) => (
                    <SelectItem key={node.id} value={node.id}>
                      {node.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-2">
              <Label>Тип связи</Label>
              <Input
                value={newLink.label}
                onChange={(e) => setNewLink({ ...newLink, label: e.target.value })}
                placeholder="содержит, связан с..."
              />
            </div>

            <div className="flex items-end">
              <Button
                onClick={handleAddLink}
                disabled={!newLink.fromId || !newLink.toId || !newLink.label}
              >
                Добавить связь
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Ошибки */}
      {error && (
        <Card className="border-red-200 bg-red-50">
          <CardContent className="pt-6">
            <p className="text-red-800">{error}</p>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
