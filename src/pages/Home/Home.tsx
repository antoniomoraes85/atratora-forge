import { Link } from 'react-router-dom';
import {
  ArrowRight, BadgeCheck, BookOpen, ChevronRight, FileImage,
  FileText, LockKeyhole, ShieldCheck, Smartphone, Zap, Target, Compass, Eye, Activity,
} from 'lucide-react';
import { TOOLS_CATALOG, type ToolDefinition } from '../../app/config/tools';
import { BlackHoleField } from '../../components/ui/BlackHoleField';
import { Logo } from '../../components/ui/Logo';
import { FeatureShowcase } from '../../components/features/FeatureShowcase';
import '../../styles/portal-sections.css';
import './home-forensics.css';

const tool = (id: string): ToolDefinition => {
  const match = TOOLS_CATALOG.find(item => item.id === id);
  if (!match) throw new Error(`Ferramenta não encontrada: ${id}`);
  return match;
};

const NEXT_MODULES = [
  { id: 'vetor-evidence', code: 'Vetor Evidence', icon: LockKeyhole, index: '01', stage: 'Fundação' },
  { id: 'vetor-reports', code: 'Vetor Reports', icon: FileText, index: '02', stage: 'Documentação' },
  { id: 'vetor-mobile', code: 'Vetor Mobile', icon: Smartphone, index: '03', stage: 'Especialização' },
] as const;

export const Home = () => (
  <div className="vf-light-home animate-fade-in">
    <section className="vf-light-hero" aria-labelledby="vf-title">
      <div className="vf-light-hero-visual" role="img"
        aria-label="Arte conceitual: lupa com impressão digital e códigos binários à esquerda, fluxos de dados dirigidos ao buraco negro à direita">
        <BlackHoleField />
        <div className="vf-light-art-brand" aria-hidden="true">
          <div className="vf-light-art-brand-rule" />
          <strong className="vf-light-art-brand-name">VETOR <span>FORENSE</span></strong>
          <small>TECNOLOGIA ATRATOR</small>
        </div>
        <div className="vf-light-visual-label" aria-hidden="true">
          <span><span className="vf-light-visual-dot" /> INVESTIGAÇÃO DIGITAL</span>
          <span className="vf-light-visual-direction">CIÊNCIA + INVESTIGAÇÃO <b>•</b> CONVERGÊNCIA FORENSE</span>
        </div>
      </div>
      <div className="vf-light-hero-content">
        <div className="vf-light-hero-primary">
          <span className="vf-light-eyebrow"><span className="vf-light-signal" /> TECNOLOGIA ATRATOR / VETOR FORENSE</span>
          <h1 id="vf-title">Análise técnica com <em>método e precisão.</em></h1>
          <p className="vf-light-hero-lead">
            Ferramentas para examinar, interpretar e documentar informações técnicas.
            Uma plataforma em evolução para evidências digitais e análise forense computacional.
          </p>
        </div>
        <div className="vf-light-hero-secondary">
          <Logo size={88} />
          <div className="vf-light-hero-actions">
            <Link to="/features" className="btn btn-primary">
              Explorar funcionalidades <ArrowRight size={16} />
            </Link>
            <Link to="/tools" className="btn btn-secondary">
              Ver catálogo <ChevronRight size={16} />
            </Link>
            <Link to="/institutional" className="vf-light-inline-link">
              Conhecer a plataforma <ChevronRight size={16} />
            </Link>
          </div>
          <div className="vf-light-hero-footnote" aria-label="Disponibilidade dos recursos">
            <span><span className="vf-light-hero-count">03</span> ferramentas disponíveis</span>
            <span className="vf-light-footnote-divider" aria-hidden="true" />
            <span><span className="vf-light-hero-count">06</span> módulos planejados</span>
          </div>
        </div>
      </div>
    </section>

    <section className="vf-light-active" aria-labelledby="vf-available">
      <div className="vf-light-heading">
        <div>
          <span className="vf-light-section-kicker">PRONTO PARA USAR</span>
          <h2 id="vf-available">Ferramentas disponíveis</h2>
          <p>Acesse diretamente os recursos técnicos já implementados.</p>
        </div>
        <span className="vf-light-status is-active"><BadgeCheck size={14} /> 3 disponíveis</span>
      </div>
      <div className="vf-light-active-grid">
        <Link className="vf-light-active-card" to="/tools/vetor-forense">
          <span className="vf-light-active-icon"><Zap size={22} strokeWidth={1.75} /></span>
          <div className="vf-light-active-content">
            <span className="vf-light-tool-eyebrow">DINÂMICA VEICULAR · EM OPERAÇÃO</span>
            <h3>{tool('vetor-forense').title}</h3>
            <p>Estimativas físicas baseadas em vestígios, medições e premissas documentadas.</p>
            <strong>Acessar análise <ArrowRight size={16} /></strong>
            <small className="vf-light-legacy-label">Análise de Dinâmica Veicular</small>
          </div>
        </Link>
        <Link className="vf-light-active-card" to="/tools/croqui-converter">
          <span className="vf-light-active-icon"><FileImage size={22} strokeWidth={1.75} /></span>
          <div className="vf-light-active-content">
            <span className="vf-light-tool-eyebrow">DOCUMENTAÇÃO VISUAL · EM OPERAÇÃO</span>
            <h3>{tool('croqui-converter').title}</h3>
            <p>Conversão local de imagens em arquivos técnicos no formato .croqui.</p>
            <strong>Acessar conversor <ArrowRight size={16} /></strong>
            <small className="vf-light-legacy-label">Conversor .CROQUI</small>
          </div>
        </Link>
        <Link className="vf-light-active-card" to="/tools/vetor-viario">
          <span className="vf-light-active-icon"><Activity size={22} strokeWidth={1.75} /></span>
          <div className="vf-light-active-content"><span className="vf-light-tool-eyebrow">SEGURANÇA VIÁRIA · EXPERIMENTAL</span><h3>Preditor de Sinistros e Estatística</h3><p>Dados abertos, gráficos comparativos e estimativas por dia e horário.</p><strong>Acessar Vetor Viário <ArrowRight size={16} /></strong></div>
        </Link>
      </div>
    </section>
    <section className="vf-light-feature-showcase vf-portal-section" id="vf-features" aria-labelledby="vf-feature-title">
      <div className="vf-portal-section-top">
        <div>
          <span className="vf-light-section-kicker">CONHEÇA A PLATAFORMA</span>
          <h2 id="vf-feature-title">Funcionalidades em destaque</h2>
          <p>Entenda o objetivo de cada módulo com ícones técnicos e status real de disponibilidade.</p>
        </div>
        <Link to="/features" className="vf-light-inline-link">Conheça todas <ArrowRight size={16} /></Link>
      </div>
      <FeatureShowcase limit={4} />
    </section>

    <section className="vf-light-roadmap" id="vf-modules" aria-labelledby="vf-modules-title">
      <div className="vf-light-heading">
        <div>
          <span className="vf-light-section-kicker">PRÓXIMAS ETAPAS</span>
          <h2 id="vf-modules-title">O próximo capítulo: evidências digitais.</h2>
          <p>Três prioridades, implementadas em sequência e verificadas antes de qualquer uso profissional.</p>
        </div>
        <span className="vf-light-roadmap-meta">Roadmap público · não operacional</span>
      </div>
      <div className="vf-light-roadmap-list">
        {NEXT_MODULES.map(({ id, code, icon: Icon, index, stage }) => {
          const item = tool(id);
          return (
            <article key={id} className="vf-light-roadmap-item">
              <span className="vf-light-roadmap-index">{index}</span>
              <span className="vf-light-roadmap-icon"><Icon size={21} strokeWidth={1.7} /></span>
              <div className="vf-light-roadmap-text">
                <h3>{item.title}</h3>
                <p>{item.description}</p>
                <small>{code} · {stage}</small>
              </div>
              <span className="vf-light-status is-planned">Planejado</span>
            </article>
          );
        })}
      </div>
      <div className="vf-light-roadmap-after">
        <span>ETAPAS FUTURAS</span>
        <p>
          Análise de Mídia Digital <b>·</b> Verificação de Documentos Digitais
          <b>·</b> Análise de Incidentes e Fraudes Digitais
        </p>
        <Link to="/tools" className="vf-light-inline-link">Catálogo completo <ArrowRight size={15} /></Link>
      </div>
    </section>

    <section className="vf-light-identity" aria-labelledby="vf-identity-title">
      <div className="vf-light-identity-heading">
        <span className="vf-light-section-kicker">IDENTIDADE ATRATOR</span>
        <h2 id="vf-identity-title">Ciência e investigação unidas pelo método.</h2>
        <p>Uma plataforma independente criada para oferecer ferramentas técnicas com precisão, transparência e responsabilidade.</p>
        <Link className="vf-light-identity-link" to="/institutional">Nossa identidade <ArrowRight size={17} /></Link>
      </div>
      <div className="vf-light-identity-grid">
        <article><Compass size={23} /><h3>Missão</h3><p>Aproximar método científico e necessidades de análise técnica.</p></article>
        <article><Eye size={23} /><h3>Visão</h3><p>Ser uma plataforma modular de referência em clareza e rigor técnico.</p></article>
        <article><Target size={23} /><h3>Valores</h3><p>Independência, transparência, responsabilidade e evolução contínua.</p></article>
      </div>
    </section>

    <section className="vf-light-process" aria-labelledby="vf-process-title">
      <div>
        <span className="vf-light-section-kicker">PRINCÍPIO DE PROJETO</span>
        <h2 id="vf-process-title">Rastreabilidade desde a origem.</h2>
        <p>Fluxo previsto para o núcleo digital, ainda sem cadeia de custódia certificada.</p>
      </div>
      <ol className="vf-light-process-steps">
        <li><span>01</span><strong>Identificar</strong><small>Origem e autorização</small></li>
        <li><span>02</span><strong>Preservar</strong><small>Integridade dos arquivos</small></li>
        <li><span>03</span><strong>Examinar</strong><small>Método e limitações</small></li>
        <li><span>04</span><strong>Documentar</strong><small>Conclusão revisável</small></li>
      </ol>
    </section>

    <section className="vf-light-resource-hub" aria-label="Guias, suporte e evolução">
      <div><BookOpen size={25} /><h2>Aprenda a utilizar</h2><p>Guias e tutoriais que distinguem funções reais e interfaces conceituais.</p><Link to="/guides">Explorar guias <ArrowRight size={16} /></Link></div>
      <div><Target size={25} /><h2>Acompanhe a evolução</h2><p>Fases de desenvolvimento, prioridades e limites de cada módulo.</p><Link to="/roadmap">Consultar roadmap <ArrowRight size={16} /></Link></div>
      <div><ShieldCheck size={25} /><h2>Tire suas dúvidas</h2><p>Entenda privacidade, escopo e condições de utilização.</p><Link to="/faq">Perguntas frequentes <ArrowRight size={16} /></Link></div>
    </section>

    <section className="vf-light-legal">
      <ShieldCheck size={19} aria-hidden="true" />
      <div>
        <h2>Ferramenta técnica não é nomeação pericial</h2>
        <p>
          Os novos módulos digitais não realizam exames ou certificações nesta versão.
          Relatórios particulares, perícias judiciais e oficiais exigem requisitos próprios;
          o software não confere habilitação nem certifica autenticidade ou cadeia de custódia.
        </p>
      </div>
      <Link to="/about" className="vf-light-inline-link">Sobre o escopo <ChevronRight size={15} /></Link>
    </section>
    <nav className="vf-light-bottom-nav" aria-label="Links complementares">
      <Link to="/guides"><BookOpen size={15} /> Guias de utilização</Link>
      <Link to="/tools">Todas as ferramentas <ArrowRight size={15} /></Link>
    </nav>
  </div>
);
