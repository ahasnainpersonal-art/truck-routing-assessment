import { describe, expect, it } from 'vitest';
import { generateMockAnalyzeResponse } from './mockData';

describe('mock route destinations', () => {
  it('terminates Bloomington, IN routes at Bloomington coordinates', () => {
    const result = generateMockAnalyzeResponse(
      'Atlanta, GA',
      'Bloomington, IN',
      '2026-12-03T08:00:00Z',
      40000,
      'auto'
    );

    expect(result.destination.query).toBe('Bloomington, IN');
    expect(result.destination.lat).toBe(39.1653);
    expect(result.destination.lon).toBe(-86.5264);
    for (const route of result.routes) {
      expect(route.geometry.at(-1)).toEqual([39.1653, -86.5264]);
    }
  });

  it('terminates Bloomington, IL routes at Bloomington Illinois coordinates', () => {
    const result = generateMockAnalyzeResponse(
      'Atlanta, GA',
      'Bloomington, IL',
      '2026-12-03T08:00:00Z',
      40000,
      25
    );

    expect(result.destination.lat).toBe(40.4842);
    expect(result.destination.lon).toBe(-88.9937);
  });
});
