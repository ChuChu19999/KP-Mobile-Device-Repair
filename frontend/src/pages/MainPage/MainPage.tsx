import { useNavigate, useOutletContext } from 'react-router-dom';
import { Player } from '@lottiefiles/react-lottie-player';
import { BiReceipt, BiUser } from 'react-icons/bi';
import packageJson from '../../../package.json';
import MobileDevAnimation from '../../shared/assets/animations/mobile_dev.json';
import Bubble from '../../shared/ui/Bubble/Bubble';
import Button from '../../shared/ui/Button/Button';
import Layout from '../../shared/ui/Layout/Layout';
import './MainPage.css';

interface MainPageContext {
  minimize?: boolean;
  role?: 'admin' | 'master' | 'reception' | null;
}

function MainPage() {
  const { minimize, role } = (useOutletContext() as MainPageContext) || {};
  const navigate = useNavigate();

  const roleLabel =
    role === 'admin'
      ? 'Администратор'
      : role === 'master'
        ? 'Мастер'
        : role === 'reception'
          ? 'Приёмщик'
          : null;

  return (
    <div className="main-page-wrapper">
      <Layout title="Главная">
        <div
          className={`main-page-container ${minimize ? 'sidebar-collapsed' : 'sidebar-expanded'}`}
        >
          <div className="welcome-content">
            <div className="welcome-text-content">
              <div className="welcome-bubbles">
                <Bubble text={`Версия ${packageJson.version}`} color="#619BEF" textColor="#fff" />
                {roleLabel && <Bubble text={roleLabel} color="#1677ff" textColor="#fff" />}
              </div>
              <h1 className="welcome-title">Ремонт мобильных устройств</h1>
              <p className="welcome-subtitle">
                Управление клиентами, устройствами, заявками и прайсом.
              </p>
              <div className="welcome-actions">
                <Button
                  type="primary"
                  onClick={() => navigate('/clients')}
                  icon={<BiUser size={18} />}
                >
                  Клиенты
                </Button>
                <Button
                  type="primary"
                  onClick={() => navigate('/orders')}
                  icon={<BiReceipt size={18} />}
                >
                  Заявки
                </Button>
              </div>
            </div>
            <div className="welcome-animation">
              <div className="animation-wrapper">
                <Player
                  autoplay
                  loop
                  src={MobileDevAnimation}
                  className="lottie-player"
                  rendererSettings={{
                    preserveAspectRatio: 'xMidYMid meet',
                    clearCanvas: true,
                    progressiveLoad: false,
                    hideOnTransparent: true,
                    renderer: 'svg',
                  }}
                />
              </div>
            </div>
          </div>
        </div>
      </Layout>
    </div>
  );
}

export default MainPage;
