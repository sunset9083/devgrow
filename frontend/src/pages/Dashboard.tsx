import { useState } from 'react';
import { generateContent } from '../api/client';
import type { GenerateContentRequest, GenerateContentResponse } from '../api/client';

export default function Dashboard() {
  const [content, setContent] = useState<GenerateContentResponse | null>(null);
  const [loading, setLoading] = useState(false);

  const handleGenerate = async (eventType: string) => {
    setLoading(true);
    try {
      const request: GenerateContentRequest = {
        event_type: eventType as any,
        github_data: {
          title: 'feat: add dark mode',
          body: 'Add dark mode support to the application',
          repository: {
            full_name: 'zc9083/devgrow'
          }
        }
      };
      const result = await generateContent(request);
      setContent(result);
    } catch (error) {
      console.error('Failed to generate content:', error);
      alert('Failed to generate content');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">
            DevGrow Dashboard
          </h1>
          <p className="mt-2 text-gray-600">
            GitHub 自动营销工具
          </p>
        </div>

        <div className="bg-white shadow rounded-lg p-6 mb-8">
          <h2 className="text-xl font-semibold mb-4">AI 内容生成测试</h2>

          <div className="grid grid-cols-3 gap-4">
            <button
              onClick={() => handleGenerate('pr_merged')}
              disabled={loading}
              className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700 disabled:opacity-50"
            >
              {loading ? '生成中...' : 'PR Merged'}
            </button>

            <button
              onClick={() => handleGenerate('release')}
              disabled={loading}
              className="bg-green-600 text-white px-4 py-2 rounded hover:bg-green-700 disabled:opacity-50"
            >
              {loading ? '生成中...' : 'Release'}
            </button>

            <button
              onClick={() => handleGenerate('push')}
              disabled={loading}
              className="bg-purple-600 text-white px-4 py-2 rounded hover:bg-purple-700 disabled:opacity-50"
            >
              {loading ? '生成中...' : 'Push'}
            </button>
          </div>

          {content && (
            <div className="mt-8 space-y-6">
              <div>
                <h3 className="text-lg font-semibold mb-2">Tweet</h3>
                <textarea
                  readOnly
                  className="w-full border rounded p-3 bg-gray-50"
                  rows={3}
                  value={content.tweet || ''}
                />
              </div>

              <div>
                <h3 className="text-lg font-semibold mb-2">LinkedIn</h3>
                <textarea
                  readOnly
                  className="w-full border rounded p-3 bg-gray-50"
                  rows={6}
                  value={content.linkedin || ''}
                />
              </div>

              <div>
                <h3 className="text-lg font-semibold mb-2">Changelog</h3>
                <textarea
                  readOnly
                  className="w-full border rounded p-3 bg-gray-50"
                  rows={8}
                  value={content.changelog || ''}
                />
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
