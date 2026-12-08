import { Link } from 'react-router-dom';
import { ArrowRight, ArrowUpRight, BadgeCheck, Clock3, CarFront, Ruler, FileImage, Layers3, ShieldCheck, FileText, Smartphone, MapPin, Map } from 'lucide-react';
import { TOOLS_CATALOG } from '../../app/config/tools';

interface FeatureView {
  id: string;
  icon: 'dynamics' | 'croqui' | 'viario' | 'evidence' | 'reports' | 'mobile' | 'map';
  summary: string;
  output: string;
  category: string;
}

const FEATURE_VIEWS: FeatureView[] = [
  {
    id: 'vetor-forense', icon: 'dynamics',
    summary: 'Reconstrua cenários de dinâmica veicular por meio de modelos físicos, medições e hipóteses explícitas.',
    output: 'Estimativas e resultados técnicos interpretáveis', category: 'FÍSICA APLICADA',
  },
  {
    id: 'croqui-converter', icon: 'croqui',
    summary: 'Converta imagens de croquis para o formato estruturado .croqui diretamente no navegador.',
    output: 'Arquivo .croqui para uso técnico', category: 'CONVERSÃO',
  },
  {
    id: 'vetor-viario', icon: 'viario',
    summary: 'Explore dados abertos de sinistros e estimativas experimentais por área, dia e horário.',
    output: 'Indicadores, gráficos e preditor experimental', category: 'SEGURANÇA VIÁRIA',
  },
  {
    id: 'vetor-evidence', icon: 'evidence',
    summary: 'Proposta de cadastro e organização de casos e arquivos, com registros de integridade e operações.',
    output: 'Módulo futuro, ainda não operacional', category: 'EVIDÊNCIAS DIGITAIS',
  },
  {
    id: 'vetor-reports', icon: 'reports',
    summary: 'Proposta de estruturação de achados, premissas e limites em documentos técnicos revisáveis.',
    output: 'Módulo futuro, ainda não operacional', category: 'DOCUMENTAÇÃO',
  },
  {
    id: 'vetor-mobile', icon: 'mobile',
    summary: 'Linha de desenvolvimento para triagem autorizada de artefatos digitais de dispositivos móveis.',
    output: 'Módulo futuro, ainda não operacional', category: 'DISPOSITIVOS',
  },
  {
    id: 'map-studio', icon: 'map',
    summary: 'Planejamento de mapas-base, referências geográficas e elementos de representação técnica.',
    output: 'Módulo em desenvolvimento, ainda não operacional', category: 'GEOREFERENCIAMENTO',
  },
];

function FeatureIcon({kind}:{kind:FeatureView['icon']}) {
  const props={size:66,strokeWidth:1.35,'aria-hidden':true as const};
  if(kind==='viario') return <svg viewBox="0 0 120 90" width="112" height="84" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M12 76 34 16M60 76 46 16M36 76 40 64m1-11 1-10m0-10 1-8" /><path d="M70 72V22m0 50h40M75 59l10-14 9 6 14-24" stroke="#986b2c"/><circle cx="108" cy="27" r="3" fill="#986b2c" stroke="none"/></svg>;
  if(kind==='dynamics') return <div className="vf-icon-pair"><CarFront {...props}/><Ruler size={37} strokeWidth={1.5} aria-hidden="true"/></div>;
  if(kind==='croqui') return <div className="vf-icon-pair"><FileImage {...props}/><Layers3 size={36} strokeWidth={1.5} aria-hidden="true"/></div>;
  if(kind==='map') return <div className="vf-icon-pair"><Map {...props}/><MapPin size={34} strokeWidth={1.5} aria-hidden="true"/></div>;
  if(kind==='evidence') return <ShieldCheck {...props}/>;
  if(kind==='reports') return <FileText {...props}/>;
  return <Smartphone {...props}/>;
}
interface FeatureShowcaseProps {
  limit?: number;
}

export const FeatureShowcase = ({ limit }: FeatureShowcaseProps) => {
  const views = typeof limit === 'number' ? FEATURE_VIEWS.slice(0, limit) : FEATURE_VIEWS;
  return (
    <div className="vf-feature-grid">
      {views.map((view, index) => {
        const feature = TOOLS_CATALOG.find(item => item.id === view.id);
        if (!feature) return null;
        const available = feature.status === 'available' && Boolean(feature.path);
        return (
          <article key={feature.id} className={`vf-feature-card${available ? ' is-operational' : ' is-planned'}`}>
            <div className="vf-feature-image">
              <div className="vf-feature-symbol" data-feature-icon={view.icon}><FeatureIcon kind={view.icon} /></div>
              <span className="vf-feature-image-index">0{index + 1}</span>
              <span className={`vf-feature-status${available ? ' is-ready' : ''}`}>
                {available ? <BadgeCheck size={14} /> : <Clock3 size={14} />}
                {available ? 'Disponível' : feature.status === 'development' ? 'Em desenvolvimento' : 'Planejado'}
              </span>
            </div>
            <div className="vf-feature-body">
              <span className="vf-feature-category">{view.category}</span>
              <h3>{feature.title}</h3>
              <p>{view.summary}</p>
              <div className="vf-feature-output">
                <strong>{available ? 'Entrega' : 'Situação atual'}</strong>
                <span>{view.output}</span>
              </div>
              {available && feature.path ? (
                <Link className="vf-feature-link" to={feature.path}>
                  Abrir ferramenta <ArrowUpRight size={17} aria-hidden="true" />
                </Link>
              ) : (
                <Link className="vf-feature-link is-quiet" to="/roadmap">
                  Consultar roadmap <ArrowRight size={17} aria-hidden="true" />
                </Link>
              )}
            </div>
          </article>
        );
      })}
    </div>
  );
};
