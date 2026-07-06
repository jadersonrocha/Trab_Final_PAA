from tkinter import Tk

from interface.janela_principal import JanelaPrincipal


def main():
    root = Tk()
    JanelaPrincipal(root)
    root.mainloop()


if __name__ == "__main__":
    main()
