import * as cdk from "aws-cdk-lib";
import { Construct } from "constructs";
import * as cognito from "aws-cdk-lib/aws-cognito";

export class AwsStack extends cdk.Stack {
  constructor(scope: Construct, id: string, props?: cdk.StackProps) {
    super(scope, id, props);

    const userPool = new cognito.UserPool(this, "AgentCoreRuntimeUserPool", {
      selfSignUpEnabled: true,
      autoVerify: { email: true },
      signInAliases: { email: true },
      standardAttributes: {
        email: { required: true, mutable: true },
      },
    });

    const domainPrefix = "test-ac-pool";

    const domain = new cognito.UserPoolDomain(
      this,
      "AgentCoreRuntimeUserPoolDomain",
      {
        userPool,
        cognitoDomain: {
          domainPrefix,
        },
      },
    );

    const userPoolClient = new cognito.UserPoolClient(
      this,
      "AgentCoreRuntimeUserPoolClient",
      {
        userPool,
        generateSecret: true,
        authFlows: {
          userPassword: true,
          adminUserPassword: true,
          userSrp: true,
        },
        oAuth: {
          flows: {
            authorizationCodeGrant: true,
            implicitCodeGrant: true,
          },
          scopes: [
            cognito.OAuthScope.EMAIL,
            cognito.OAuthScope.OPENID,
            cognito.OAuthScope.PROFILE,
          ],
          callbackUrls: ["https://example.com/callback"],
          logoutUrls: ["https://example.com/logout"],
        },
      },
    );

    const discovery = ` https://cognito-idp.us-east-1.amazonaws.com/${userPool.userPoolId}/.well-known/openid-configuration`;

    new cdk.CfnOutput(this, "Discovery URI", {
      value: discovery,
      description: "The discovery URI for the user pool",
    });

    new cdk.CfnOutput(this, "Client ID", {
      value: userPoolClient.userPoolClientId,
      description: "The ID of the user pool client",
    });
  }
}
