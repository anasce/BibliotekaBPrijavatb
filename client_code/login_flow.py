from anvil import *
import anvil.server
import anvil.users


from LoginDialog import LoginDialog
from SignupDialog import SignupDialog
from ForgottenPasswordDialog import ForgottenPasswordDialog
from PasswordResetDialog import PasswordResetDialog


def login_with_form(allow_cancel=False):
  """Log in by popping up the custom LoginDialog"""
  d = LoginDialog()

  BUTTONS = [("Prijava", "login", "primary")]
  if allow_cancel:
    BUTTONS += [("Odustajanje", None)]
  
  while anvil.users.get_user() is None:
    choice = alert(d, title="Prijava", dismissible=allow_cancel, buttons=BUTTONS)
    
    if choice == 'login':
      try:
        anvil.users.login_with_email(d.email_box.text, d.password_box.text, remember=True)
      except anvil.users.EmailNotConfirmed:
        d.confirm_lnk.visible = True
      except anvil.users.AuthenticationFailed as e:
        print(str(e.args[0]))
        if str(e.args[0])=="Incorrect email address or password":
          d.login_err_lbl.text="E-mail adresa ili šifra nisu dobri"
        elif  str(e.args[0])=="This account has not been enabled by an administrator": 
          d.login_err_lbl.text="Ovaj nalog nema odobrenje za pristup"
        else:
           d.login_err_lbl.text = str(e.args[0])
           #d.login_err_lbl.text = "E-mail adresa ili šifra nisu dobri"
        d.login_err_lbl.visible = True
        
    elif choice == 'reset_password':
      fp = ForgottenPasswordDialog(d.email_box.text)
      
      if alert(fp, title='Zaboravljena šifra', buttons=[("Promjena šifre", True, "primary"), ("Odustajanje", False)]):
        
        if anvil.server.call('_send_password_reset', fp.email_box.text):
          alert(f"E-mail poruka za resetovanje passworda će biti poslana na  {fp.email_box.text}.")
        else:
          alert("To korisničko ime ne postoji u bazi.")
        
    elif choice == 'confirm_email':
      if anvil.server.call('_send_email_confirm_link', d.email_box.text):
        alert(f"A new confirmation email has been sent to {d.email_box.text}.")
      else:
        alert(f"'{d.email_box.text}' is not an unconfirmed user account.")
      d.confirm_lnk.visible = False
    
    elif choice is None and allow_cancel:
      break

      
def signup_with_form():
  d = SignupDialog()

  while True:
    if not alert(d, title="Sign Up", buttons=[("Sign Up", True, 'primary'), ("Cancel", False)]):
      return
    
    if d.password_box.text != d.password_repeat_box.text:
      d.signup_err_lbl.text = 'Passwords do not match. Try again.'
      d.signup_err_lbl.visible = True
      continue
    
    err = anvil.server.call('_do_signup', d.email_box.text, d.name_box.text, d.password_box.text)
    if err is not None:
      d.signup_err_lbl.text = err
      d.signup_err_lbl.visible = True
    else:
      alert(f"We have sent a confirmation email to {d.email_box.text}.\n\nCheck your email, and click on the link.")
      return
  
    
def do_email_confirm_or_reset():
  """Check whether the user has arrived from an email-confirmation link or a password reset, and pop up any necessary dialogs.
     Call this function from the 'show' event on your startup form.
  """
  h = anvil.get_url_hash()
  if isinstance(h, dict) and 'email' in h:
    if 'pwreset' in h:
      if not anvil.server.call('_is_password_key_correct', h['email'], h['pwreset']):
        alert("Ovo nije validan link za reset šifre.")
        return

      while True:
        
        pwr = PasswordResetDialog()
        if not alert(pwr, title="Promjena šifre", buttons=[("Promjena šifre", True, 'primary'), ("Odustajanje", False)]):
          return
        if pwr.pw_box.text != pwr.pw_repeat_box.text:
          alert("Šifre se ne poklapaju. Pokušajte ponovo.")
        else:
          break
  
      if anvil.server.call('_perform_password_reset', h['email'], h['pwreset'], pwr.pw_box.text):
        alert("Vaša šifra je promijenjena. Prijavljeni ste.")
      else:
        alert("Ovo nije nalidan link za reset šifre")

        
    elif 'confirm' in h:
      if anvil.server.call('_confirm_email_address', h['email'], h['confirm']):
        alert("Thanks for confirming your email address. You are now logged in.")
      else:
        alert("This confirmation link is not valid. Perhaps you have already confirmed your address?\n\nTry logging in normally.")
 
     
  