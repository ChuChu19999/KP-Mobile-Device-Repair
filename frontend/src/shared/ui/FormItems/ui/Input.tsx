import React from 'react';
import { Input as AntInput } from 'antd';
import './FormItems.css';

const Input = Object.assign(
  (props: React.ComponentProps<typeof AntInput>) => <AntInput {...props} />,
  {
    TextArea: AntInput.TextArea,
    Password: AntInput.Password,
  }
);

export default Input;
