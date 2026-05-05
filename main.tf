terraform {
  backend "s3" {
    bucket = "voice-guard-terraform-state-37891" # Put your bucket name here
    key    = "state/terraform.tfstate"
    region = "us-east-1"
  }
}
provider "aws" {
  region = "us-east-1" # You can change this to your preferred region
}

resource "aws_instance" "voice_guard_server" {
  ami           = "ami-0c7217cdde317cfec" # Ubuntu 22.04 LTS (Verify for your region)
  instance_type = "t2.micro"             # Stays in Free Tier
  key_name      = "voice-guard-key"      # The name of the key you created in AWS

  vpc_security_group_ids = [aws_security_group.voice_guard_sg.id]

  tags = {
    Name = "VoiceGuard-Production"
  }
}

resource "aws_security_group" "voice_guard_sg" {
  name        = "voice-guard-sg"
  description = "Allow UI and SSH traffic"

  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    from_port   = 8000
    to_port     = 8000
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}