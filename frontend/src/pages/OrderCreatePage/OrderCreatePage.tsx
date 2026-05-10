import { OrderCreateForm } from '../../features/OrderCreateForm';
import Layout from '../../shared/ui/Layout/Layout';

import './OrderCreatePage.css';

export default function OrderCreatePage() {
  return (
    <Layout title="Новая заявка">
      <OrderCreateForm />
    </Layout>
  );
}
