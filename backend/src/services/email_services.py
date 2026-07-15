import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from core.config import settings
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EmailService:
    """邮件服务类"""
    
    def __init__(self):
        self.smtp_host = settings.SMTP_HOST
        self.smtp_port = settings.SMTP_PORT
        self.smtp_user = settings.SMTP_USER
        self.smtp_password = settings.SMTP_PASSWORD
        self.smtp_from = settings.SMTP_FROM or settings.SMTP_USER
        self.smtp_use_tls = settings.SMTP_USE_TLS
        self.frontend_url = settings.FRONTEND_URL
    
    def _send_email(self, to_email: str, subject: str, html_content: str) -> bool:
        """
        发送邮件的核心方法
        
        Args:
            to_email: 收件人邮箱
            subject: 邮件主题
            html_content: HTML 内容
            
        Returns:
            是否发送成功
        """
        # 如果没有配置 SMTP，打印邮件内容到控制台（开发模式）
        if not self.smtp_user or not self.smtp_password:
            logger.warning("SMTP 未配置，邮件内容将打印到控制台")
            print(f"\n{'='*60}")
            print(f"收件人: {to_email}")
            print(f"主题: {subject}")
            print(f"内容:\n{html_content}")
            print(f"{'='*60}\n")
            return True
        
        try:
            msg = MIMEMultipart()
            msg['From'] = self.smtp_from
            msg['To'] = to_email
            msg['Subject'] = subject
            
            msg.attach(MIMEText(html_content, 'html', 'utf-8'))
            
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                if self.smtp_use_tls:
                    server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            
            logger.info(f"邮件已发送到 {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"发送邮件失败: {e}")
            return False
    
    def send_verification_email(self, to_email: str, verification_token: str) -> bool:
        """
        发送邮箱验证邮件
        
        Args:
            to_email: 收件人邮箱
            verification_token: 验证令牌
            
        Returns:
            是否发送成功
        """
        verify_url = f"{self.frontend_url}/verify-email?token={verification_token}"
        
        subject = f"验证您的邮箱 - {settings.PROJECT_NAME}"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: #4f46e5; color: white; padding: 20px; text-align: center; border-radius: 8px 8px 0 0; }}
                .content {{ background: #f9fafb; padding: 30px; border-radius: 0 0 8px 8px; }}
                .button {{ display: inline-block; background: #4f46e5; color: white; padding: 12px 30px; text-decoration: none; border-radius: 6px; font-weight: bold; }}
                .footer {{ margin-top: 20px; font-size: 12px; color: #666; text-align: center; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>欢迎加入 {settings.PROJECT_NAME}！</h1>
                </div>
                <div class="content">
                    <p>您好，</p>
                    <p>感谢您注册我们的服务。请点击下面的按钮验证您的邮箱地址：</p>
                    <p style="text-align: center; margin: 30px 0;">
                        <a href="{verify_url}" class="button">验证邮箱</a>
                    </p>
                    <p>如果按钮无法点击，请复制以下链接到浏览器：</p>
                    <p style="word-break: break-all; background: #e5e7eb; padding: 10px; border-radius: 4px;">
                        {verify_url}
                    </p>
                    <p>此验证链接将在 24 小时后过期。</p>
                    <p>如果您没有注册我们的服务，请忽略此邮件。</p>
                </div>
                <div class="footer">
                    <p>这是一封自动发送的邮件，请勿回复。</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return self._send_email(to_email, subject, html_content)
    
    def send_password_reset_email(self, to_email: str, reset_token: str) -> bool:
        """
        发送密码重置邮件
        
        Args:
            to_email: 收件人邮箱
            reset_token: 重置令牌
            
        Returns:
            是否发送成功
        """
        reset_url = f"{self.frontend_url}/reset-password?token={reset_token}"
        
        subject = f"重置您的密码 - {settings.PROJECT_NAME}"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: #dc2626; color: white; padding: 20px; text-align: center; border-radius: 8px 8px 0 0; }}
                .content {{ background: #f9fafb; padding: 30px; border-radius: 0 0 8px 8px; }}
                .button {{ display: inline-block; background: #dc2626; color: white; padding: 12px 30px; text-decoration: none; border-radius: 6px; font-weight: bold; }}
                .footer {{ margin-top: 20px; font-size: 12px; color: #666; text-align: center; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>密码重置请求</h1>
                </div>
                <div class="content">
                    <p>您好，</p>
                    <p>我们收到了您的密码重置请求。请点击下面的按钮重置您的密码：</p>
                    <p style="text-align: center; margin: 30px 0;">
                        <a href="{reset_url}" class="button">重置密码</a>
                    </p>
                    <p>如果按钮无法点击，请复制以下链接到浏览器：</p>
                    <p style="word-break: break-all; background: #e5e7eb; padding: 10px; border-radius: 4px;">
                        {reset_url}
                    </p>
                    <p>此重置链接将在 1 小时后过期。</p>
                    <p>如果您没有请求重置密码，请忽略此邮件，您的密码不会被更改。</p>
                </div>
                <div class="footer">
                    <p>这是一封自动发送的邮件，请勿回复。</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return self._send_email(to_email, subject, html_content)
    
    def send_account_activation_email(self, to_email: str, username: str) -> bool:
        """
        发送账户激活通知邮件
        
        Args:
            to_email: 收件人邮箱
            username: 用户名
            
        Returns:
            是否发送成功
        """
        subject = f"您的账户已激活 - {settings.PROJECT_NAME}"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: #16a34a; color: white; padding: 20px; text-align: center; border-radius: 8px 8px 0 0; }}
                .content {{ background: #f9fafb; padding: 30px; border-radius: 0 0 8px 8px; }}
                .footer {{ margin-top: 20px; font-size: 12px; color: #666; text-align: center; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>账户已激活！</h1>
                </div>
                <div class="content">
                    <p>您好 {username or to_email}，</p>
                    <p>您的账户已成功激活，现在可以正常使用所有功能了。</p>
                    <p>登录地址：<a href="{self.frontend_url}/login">{self.frontend_url}/login</a></p>
                    <p>如有任何问题，请联系我们的支持团队。</p>
                </div>
                <div class="footer">
                    <p>这是一封自动发送的邮件，请勿回复。</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return self._send_email(to_email, subject, html_content)
    
    def send_account_deactivation_email(self, to_email: str, username: str) -> bool:
        """
        发送账户禁用通知邮件
        
        Args:
            to_email: 收件人邮箱
            username: 用户名
            
        Returns:
            是否发送成功
        """
        subject = f"您的账户已被禁用 - {settings.PROJECT_NAME}"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: #7c2d12; color: white; padding: 20px; text-align: center; border-radius: 8px 8px 0 0; }}
                .content {{ background: #f9fafb; padding: 30px; border-radius: 0 0 8px 8px; }}
                .footer {{ margin-top: 20px; font-size: 12px; color: #666; text-align: center; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>账户已禁用</h1>
                </div>
                <div class="content">
                    <p>您好 {username or to_email}，</p>
                    <p>我们很抱歉地通知您，您的账户已被管理员禁用。</p>
                    <p>如果您认为这是一个错误，或者有任何疑问，请联系我们的支持团队。</p>
                </div>
                <div class="footer">
                    <p>这是一封自动发送的邮件，请勿回复。</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return self._send_email(to_email, subject, html_content)
    
    def send_email_verification_code(self, to_email: str, code: str) -> bool:
        """
        发送邮箱验证码
        
        Args:
            to_email: 收件人邮箱
            code: 6位数字验证码
            
        Returns:
            是否发送成功
        """
        subject = f"您的验证码 - {settings.PROJECT_NAME}"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: #4f46e5; color: white; padding: 20px; text-align: center; border-radius: 8px 8px 0 0; }}
                .content {{ background: #f9fafb; padding: 30px; border-radius: 0 0 8px 8px; }}
                .code {{ display: inline-block; background: #1f2937; color: white; font-size: 32px; font-weight: bold; padding: 15px 30px; letter-spacing: 8px; border-radius: 8px; }}
                .footer {{ margin-top: 20px; font-size: 12px; color: #666; text-align: center; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>验证码</h1>
                </div>
                <div class="content">
                    <p>您好，</p>
                    <p>以下是您的注册验证码：</p>
                    <p style="text-align: center; margin: 30px 0;">
                        <span class="code">{code}</span>
                    </p>
                    <p>验证码有效期为 5 分钟，请尽快完成验证。</p>
                    <p>如果您没有进行注册操作，请忽略此邮件。</p>
                </div>
                <div class="footer">
                    <p>这是一封自动发送的邮件，请勿回复。</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return self._send_email(to_email, subject, html_content)


# 单例实例
email_service = EmailService()