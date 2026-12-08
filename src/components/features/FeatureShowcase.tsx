import { Link } from 'react-router-dom';
import { ArrowRight, ArrowUpRight, BadgeCheck, Clock3 } from 'lucide-react';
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

const spriteIndex: Record<FeatureView['icon'],number>={dynamics:0,croqui:1,viario:2,evidence:3,reports:4,mobile:5,map:6};
function FeatureIcon({kind}:{kind:FeatureView['icon']}) {
 const i=spriteIndex[kind];
 return <span aria-hidden="true" className="vf-real-icon" style={{backgroundImage:'url('+import.meta.env.BASE_URL+'feature-icons/realistic.webp)',backgroundPosition:(i%4)*100/3+'% '+Math.floor(i/4)*100+'%'}}/>;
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
