from setuptools import find_packages,setup

setup(name="chat-bot",
       version="0.0.1",
       author="ayush bhujade",
       author_email="ayushbhujade2005@gmail.com",
       packages=find_packages(),
       install_requires=['langchain-astradb','langchain'])