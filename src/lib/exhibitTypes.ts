export interface ChartSeries {
  name: string;
  data: number[];
}

export interface ChartSpec {
  type?: 'bar' | 'line' | 'hbar';
  title?: string;
  categories?: string[];
  series?: ChartSeries[];
  y_axis_format?: string;
  footnote?: string;
}

export interface AgendaItem {
  date?: string;
  time?: string;
  title: string;
  detail?: string;
}

export interface FigureSpec {
  src: string;
  alt?: string;
  caption?: string;
  source?: string;
  sourceUrl?: string;
}

export interface QuoteSpec {
  text: string;
  attribution?: string;
  role?: string;
}

export interface TvChartSpec {
  symbol: string;
  range?: string;
  caption?: string;
}

export interface EmbedSpec {
  type: 'x' | 'youtube';
  url: string;
  caption?: string;
}

export interface TableSpec {
  caption?: string;
  headers: string[];
  rows: string[][];
}
